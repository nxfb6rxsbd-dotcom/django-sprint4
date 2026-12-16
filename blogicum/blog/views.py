from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User


def paginate(request, posts):
    return Paginator(posts.with_details(), POSTS_BY_PAGE).get_page(
        request.GET.get('page')
    )


def index(request):
    page = paginate(request, Post.objects.published())
    return render(request, 'blog/index.html', {'page_obj': page})


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': paginate(request, category.posts.published()),
    })


def profile(request, username):
    author = get_object_or_404(User, username=username)
    posts = author.posts.all()
    if author != request.user:
        posts = posts.published()
    return render(request, 'blog/profile.html', {
        'profile': author, 'page_obj': paginate(request, posts),
    })


@login_required
def edit_profile(request):
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )
    if form.is_valid():
        return redirect('blog:profile', username=form.save().username)
    return render(request, 'blog/user.html', {'form': form})


def visible_post(user, post_id):
    posts = Post.objects.select_related('author', 'category', 'location')
    if user.is_authenticated:
        posts = posts.published() | posts.filter(author=user)
    else:
        posts = posts.published()
    return get_object_or_404(posts, pk=post_id)


def render_detail(request, post, form):
    return render(request, 'blog/detail.html', {
        'post': post, 'form': form,
        'comments': post.comments.select_related('author'),
    })


def post_detail(request, post_id):
    post = visible_post(request.user, post_id)
    return render_detail(request, post, CommentForm())


def post_editor(request, post=None):
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None, instance=post,
    )
    if form.is_valid():
        form.instance.author = request.user
        saved = form.save()
        if post is None:
            return redirect('blog:profile', username=request.user.username)
        return redirect('blog:post_detail', post_id=saved.pk)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def create_post(request):
    return post_editor(request)


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    return post_editor(request, post)


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id, author=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {
        'form': PostForm(instance=post),
    })


@login_required
def add_comment(request, post_id):
    post = visible_post(request.user, post_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if not form.is_valid():
            return render_detail(request, post, form)
        form.instance.author = request.user
        form.instance.post = post
        form.save()
    return redirect('blog:post_detail', post_id=post_id)


def own_comment(request, post_id, comment_id):
    return get_object_or_404(
        Comment, post_id=post_id, pk=comment_id, author=request.user
    )


@login_required
def edit_comment(request, post_id, comment_id):
    comment = own_comment(request, post_id, comment_id)
    form = CommentForm(
        request.POST if request.method == 'POST' else None, instance=comment
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'form': form, 'comment': comment,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = own_comment(request, post_id, comment_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
