from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True, allow_unicode=True)

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Post(models.Model):
    STATUS_CHOICES = (
        ('draft', 'پیش‌نویس'),
        ('published', 'منتشر شده'),
    )

    title = models.CharField(max_length=200, verbose_name="عنوان")
    slug = models.SlugField(unique=True, blank=True, verbose_name="اسلاگ")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='posts',
        verbose_name="دسته‌بندی"
    )
    description = models.TextField(max_length=3000, verbose_name="متن خبر")
    image = models.ImageField(upload_to='posts/', verbose_name="تصویر", blank=True, null=True)

    author = models.CharField(max_length=100, blank=True, null=True, verbose_name="نویسنده")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="وضعیت")
    is_featured = models.BooleanField(default=False, verbose_name="خبر ویژه")
    views_count = models.PositiveIntegerField(default=0, verbose_name="تعداد بازدید")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاریخ بروزرسانی")

    class Meta:
        verbose_name = "خبر"
        verbose_name_plural = "خبرها"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    @property
    def likes_count(self):
        return self.reactions.filter(reaction_type='like').count()

    @property
    def dislikes_count(self):
        return self.reactions.filter(reaction_type='dislike').count()

    def __str__(self):
        return self.title


class Reaction(models.Model):
    REACTION_CHOICES = (
        ('like', 'لایک'),
        ('dislike', 'دیسلایک'),
    )

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='reactions', verbose_name="خبر")
    ip = models.GenericIPAddressField(verbose_name="آی‌پی")
    reaction_type = models.CharField(max_length=10, choices=REACTION_CHOICES, verbose_name="نوع واکنش")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")

    class Meta:
        unique_together = ('post', 'ip')
        verbose_name = "واکنش"
        verbose_name_plural = "واکنش‌ها"

    def __str__(self):
        return f"{self.ip} - {self.post.title} - {self.reaction_type}"
