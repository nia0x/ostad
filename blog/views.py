
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, F, Count # Count برای محاسبه لایک/دیسلایک اگر لازم شد
from django.http import HttpResponseBadRequest
from .models import Post, Reaction, Category

def get_user_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0]
    return request.META.get("REMOTE_ADDR")

def index_blog(request):
    search_query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()

    categories = Category.objects.all()

    base_posts_query = Post.objects.filter(status="published").select_related("category")

    featured_posts = (
        base_posts_query.filter(is_featured=True)
        .order_by("-created_at")[:3]
    )

    latest_posts = (
        base_posts_query
        .order_by("-created_at")[:6]
    )
    
    posts_qs = base_posts_query
    
    if search_query:
        posts_qs = posts_qs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if category_slug:
        posts_qs = posts_qs.filter(category__slug=category_slug)

    posts = posts_qs.order_by("-created_at")



    context = {
        "posts": posts,
        "latest_posts": latest_posts,
        "categories": categories,
        "featured_posts": featured_posts,
        "search_query": search_query,
        "selected_category": category_slug,
    }

    return render(request, "blog/index.html", context)


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status="published")

    Post.objects.filter(pk=post.pk).update(
        views_count=F("views_count") + 1
    )
    post.refresh_from_db() 

    user_ip = get_user_ip(request)

    user_reaction = None
    if user_ip:
        user_reaction = Reaction.objects.filter(
            post=post,
            ip=user_ip
        ).first()

    related_posts = (
        Post.objects.filter(
            category=post.category,
            status="published"
        )
        .exclude(id=post.id)
        .order_by("-created_at")[:4]
    )

    context = {
        "post": post,
        "user_reaction": user_reaction,
        "related_posts": related_posts,
        "like_count": Reaction.objects.filter(post=post, reaction_type='like').count(),
        "dislike_count": Reaction.objects.filter(post=post, reaction_type='dislike').count(),
    }

    return render(request, "blog/detail.html", context)


def react_post(request, pk, reaction_type):

    if request.method != "POST":
        return HttpResponseBadRequest("Invalid request method") 

    if reaction_type not in ["like", "dislike"]:
        return HttpResponseBadRequest("Invalid reaction type") 

    post = get_object_or_404(Post, pk=pk, status="published")
    user_ip = get_user_ip(request)

    if not user_ip:
        return HttpResponseBadRequest("Could not detect IP address") 
    reaction, created = Reaction.objects.get_or_create(
        post=post,
        ip=user_ip,
        defaults={"reaction_type": reaction_type},
    )

    if not created: 
        if reaction.reaction_type == reaction_type:
            reaction.delete()
            return redirect("blog:post-detail", slug=post.slug) 
        else:
            reaction.reaction_type = reaction_type
            reaction.save(update_fields=["reaction_type"])
    
    return redirect("blog:post-detail", slug=post.slug)


def contact_view(request):
    return render(request, "blog/contact.html")

def terms_view(request):
    return render(request, "blog/terms.html")

def about_view(request):
    return render(request, "blog/about.html")

def news_list_view(request):
    posts = Post.objects.filter(status="published").order_by("-created_at")
    return render(request, "blog/news_list.html", {"posts": posts})

def category_detail_view(request, slug):
        """
        این ویو، یک دسته بندی را بر اساس اسلاگ آن پیدا کرده
        و تمام پست‌های منتشر شده مربوط به آن دسته را نمایش می‌دهد.
        """
        category = get_object_or_404(Category, slug=slug)
        
        posts_in_category = Post.objects.filter(
            category=category, 
            status='published'
        ).select_related('category').order_by('-created_at')
        
        context = {
            'category': category,
            'posts': posts_in_category
        }
        return render(request, 'blog/category_detail.html', context)





def category_list(request):
    categories = Category.objects.all()

    context = {
        "categories": categories
    }

    return render(request, "blog/category_list.html", context)








from django.shortcuts import render, get_object_or_404
from .models import Post, Category


def category_detail_view(request, slug):

    category = get_object_or_404(Category, slug=slug)

    posts = Post.objects.filter(
        category=category,
        status="published"
    ).order_by("-created_at")

    context = {
        "category": category,
        "posts": posts
    }

    return render(request, "blog/category_detail.html", context)







def search_view(request):
    query = request.GET.get('q')
    results = []

    if query:
        results = Post.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    context = {
        'query': query,
        'results': results
    }
    return render(request, 'blog/search_results.html', context)
