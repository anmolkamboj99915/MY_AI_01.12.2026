from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.http import HttpResponseRedirect
from .models import Post, Comment
from .forms import PostForm, CommentForm

class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        return Post.objects.filter(status='published').order_by('-created_at')

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.get_object()
        context['comments'] = post.comments.filter(active=True)
        context['comment_form'] = CommentForm()
        return context

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    success_url = reverse_lazy('blog:post_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'
    context_object_name = 'post'

    def dispatch(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return HttpResponseRedirect(reverse_lazy('blog:post_detail', kwargs={'pk': post.pk}))
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse_lazy('blog:post_detail', kwargs={'pk': self.object.pk})

class PostDeleteView(LoginRequiredMixin, DeleteView):
    model = Post
    template_name = 'blog/post_confirm_delete.html'
    success_url = reverse_lazy('blog:post_list')

    def dispatch(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return HttpResponseRedirect(reverse_lazy('blog:post_detail', kwargs={'pk': post.pk}))
        return super().dispatch(request, *args, **kwargs)

@method_decorator(login_required, name='dispatch')
class CommentCreateView(View):
    def post(self, request, post_pk):
        post = get_object_or_404(Post, pk=post_pk)
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            return redirect('blog:post_detail', pk=post.pk)
        else:
            return render(request, 'blog/post_detail.html', {
                'post': post,
                'comments': post.comments.filter(active=True),
                'comment_form': form
            })

@method_decorator(login_required, name='dispatch')
class CommentUpdateView(View):
    def post(self, request, post_pk, comment_pk):
        comment = get_object_or_404(Comment, pk=comment_pk)
        post = get_object_or_404(Post, pk=post_pk)

        if comment.author != request.user:
            return HttpResponseRedirect(reverse_lazy('blog:post_detail', kwargs={'pk': post.pk}))

        form = CommentForm(request.POST, instance=comment)

        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', pk=post.pk)
        else:
            return render(request, 'blog/post_detail.html', {
                'post': post,
                'comments': post.comments.filter(active=True),
                'comment_form': form
            })

@method_decorator(login_required, name='dispatch')
class CommentDeleteView(View):
    def post(self, request, post_pk, comment_pk):
        comment = get_object_or_404(Comment, pk=comment_pk)
        post = get_object_or_404(Post, pk=post_pk)

        if comment.author != request.user:
            return HttpResponseRedirect(reverse_lazy('blog:post_detail', kwargs={'pk': post.pk}))

        comment.delete()
        return redirect('blog:post_detail', pk=post.pk)