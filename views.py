from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from .models import Post, Profile
from .forms import RegisterForm, PostForm, CommentForm, ProfileForm

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'social/register.html', {'form': form})

@login_required
def home(request):
    form = PostForm()
    posts = Post.objects.all().select_related('author').prefetch_related('comments', 'likes')
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Post created!')
            return redirect('home')
    return render(request, 'social/home.html', {'posts': posts, 'form': form, 'comment_form': CommentForm()})

@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
            return redirect('post_detail', pk=pk)
    return render(request, 'social/post_detail.html', {'post': post, 'comment_form': CommentForm()})

@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, 'Post deleted.')
    return redirect('home')

@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
    return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile = profile_user.profile
    posts = Post.objects.filter(author=profile_user)
    return render(request, 'social/profile.html', {'profile_user': profile_user, 'profile': profile, 'posts': posts})

@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'social/edit_profile.html', {'form': form})

@login_required
def follow_user(request, username):
    target = get_object_or_404(User, username=username)
    if target != request.user:
        if request.user in target.profile.followers.all():
            target.profile.followers.remove(request.user)
        else:
            target.profile.followers.add(request.user)
    return redirect('profile', username=username)

@login_required
def search_users(request):
    q = request.GET.get('q', '')
    users = User.objects.filter(Q(username__icontains=q) | Q(email__icontains=q)).exclude(id=request.user.id) if q else []
    return render(request, 'social/search.html', {'users': users, 'q': q})
