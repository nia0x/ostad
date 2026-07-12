
from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path('', views.index_blog, name='index-blog'),
    path('post/<slug:slug>/', views.post_detail, name='post-detail'), 
    path('post/<int:pk>/react/<str:reaction_type>/', views.react_post, name='react-post'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'), 
    path('terms/', views.terms_view, name='terms'),  
    path('news/', views.news_list_view, name='news-list'),
    path('category/<slug:slug>/', views.category_detail_view, name='category-detail'),
    path("categories/", views.category_list, name="category-list"),
    path("topics/<slug:slug>/", views.category_detail_view, name="category-detail"),
    path('search/', views.search_view, name='search'),

]   
