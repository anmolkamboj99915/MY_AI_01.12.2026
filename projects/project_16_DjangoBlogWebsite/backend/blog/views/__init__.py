from django.http import JsonResponse
from django.views import View
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import BlogPost, Comment
import json

class BlogPostListView(LoginRequiredMixin, View):
    """
    View for listing, creating, and deleting blog posts.
    """

    @method_decorator(login_required)
    def get(self, request):
        try:
            posts = BlogPost.objects.all().order_by('-created_at')
            data = [{
                'id': post.id,
                'title': post.title,
                'content': post.content,
                'author': post.author.username,
                'created_at': post.created_at.isoformat(),
                'updated_at': post.updated_at.isoformat()
            } for post in posts]
            return JsonResponse({'posts': data}, status=200)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @method_decorator(login_required)
    @method_decorator(require_http_methods(["POST"]))
    def post(self, request):
        try:
            data = json.loads(request.body)
            title = data.get('title')
            content = data.get('content')

            if not title or not content:
                return JsonResponse({'error': 'Title and content are required'}, status=400)

            post = BlogPost.objects.create(
                title=title,
                content=content,
                author=request.user
            )
            return JsonResponse({
                'id': post.id,
                'title': post.title,
                'content': post.content,
                'author': post.author.username,
                'created_at': post.created_at.isoformat(),
                'updated_at': post.updated_at.isoformat()
            }, status=201)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

class BlogPostDetailView(LoginRequiredMixin, View):
    """
    View for retrieving, updating, and deleting a single blog post.
    """

    @method_decorator(login_required)
    def get(self, request, post_id):
        try:
            post = BlogPost.objects.get(id=post_id)
            return JsonResponse({
                'id': post.id,
                'title': post.title,
                'content': post.content,
                'author': post.author.username,
                'created_at': post.created_at.isoformat(),
                'updated_at': post.updated_at.isoformat()
            }, status=200)
        except BlogPost.DoesNotExist:
            return JsonResponse({'error': 'Post not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @method_decorator(login_required)
    @method_decorator(require_http_methods(["PUT", "PATCH"]))
    def put(self, request, post_id):
        try:
            post = BlogPost.objects.get(id=post_id)
            if post.author != request.user:
                return JsonResponse({'error': 'You do not have permission to edit this post'}, status=403)

            data = json.loads(request.body)
            title = data.get('title')
            content = data.get('content')

            if not title or not content:
                return JsonResponse({'error': 'Title and content are required'}, status=400)

            with transaction.atomic():
                post.title = title
                post.content = content
                post.save()

            return JsonResponse({
                'id': post.id,
                'title': post.title,
                'content': post.content,
                'author': post.author.username,
                'created_at': post.created_at.isoformat(),
                'updated_at': post.updated_at.isoformat()
            }, status=200)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except BlogPost.DoesNotExist:
            return JsonResponse({'error': 'Post not found'}, status=404)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @method_decorator(login_required)
    @method_decorator(require_http_methods(["DELETE"]))
    def delete(self, request, post_id):
        try:
            post = BlogPost.objects.get(id=post_id)
            if post.author != request.user:
                return JsonResponse({'error': 'You do not have permission to delete this post'}, status=403)

            with transaction.atomic():
                post.delete()

            return JsonResponse({'message': 'Post deleted successfully'}, status=200)
        except BlogPost.DoesNotExist:
            return JsonResponse({'error': 'Post not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

class CommentListView(LoginRequiredMixin, View):
    """
    View for listing and creating comments on a blog post.
    """

    @method_decorator(login_required)
    def get(self, request, post_id):
        try:
            post = BlogPost.objects.get(id=post_id)
            comments = Comment.objects.filter(post=post).order_by('created_at')
            data = [{
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.username,
                'created_at': comment.created_at.isoformat(),
                'post_id': comment.post.id
            } for comment in comments]
            return JsonResponse({'comments': data}, status=200)
        except BlogPost.DoesNotExist:
            return JsonResponse({'error': 'Post not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @method_decorator(login_required)
    @method_decorator(require_http_methods(["POST"]))
    def post(self, request, post_id):
        try:
            post = BlogPost.objects.get(id=post_id)
            data = json.loads(request.body)
            content = data.get('content')

            if not content:
                return JsonResponse({'error': 'Content is required'}, status=400)

            comment = Comment.objects.create(
                content=content,
                author=request.user,
                post=post
            )
            return JsonResponse({
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.username,
                'created_at': comment.created_at.isoformat(),
                'post_id': comment.post.id
            }, status=201)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except BlogPost.DoesNotExist:
            return JsonResponse({'error': 'Post not found'}, status=404)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

class CommentDetailView(LoginRequiredMixin, View):
    """
    View for retrieving, updating, and deleting a single comment.
    """

    @method_decorator(login_required)
    def get(self, request, comment_id):
        try:
            comment = Comment.objects.get(id=comment_id)
            return JsonResponse({
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.username,
                'created_at': comment.created_at.isoformat(),
                'post_id': comment.post.id
            }, status=200)
        except Comment.DoesNotExist:
            return JsonResponse({'error': 'Comment not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @method_decorator(login_required)
    @method_decorator(require_http_methods(["PUT", "PATCH"]))
    def put(self, request, comment_id):
        try:
            comment = Comment.objects.get(id=comment_id)
            if comment.author != request.user:
                return JsonResponse({'error': 'You do not have permission to edit this comment'}, status=403)

            data = json.loads(request.body)
            content = data.get('content')

            if not content:
                return JsonResponse({'error': 'Content is required'}, status=400)

            with transaction.atomic():
                comment.content = content
                comment.save()

            return JsonResponse({
                'id': comment.id,
                'content': comment.content,
                'author': comment.author.username,
                'created_at': comment.created_at.isoformat(),
                'post_id': comment.post.id
            }, status=200)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Comment.DoesNotExist:
            return JsonResponse({'error': 'Comment not found'}, status=404)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @method_decorator(login_required)
    @method_decorator(require_http_methods(["DELETE"]))
    def delete(self, request, comment_id):
        try:
            comment = Comment.objects.get(id=comment_id)
            if comment.author != request.user:
                return JsonResponse({'error': 'You do not have permission to delete this comment'}, status=403)

            with transaction.atomic():
                comment.delete()

            return JsonResponse({'message': 'Comment deleted successfully'}, status=200)
        except Comment.DoesNotExist:
            return JsonResponse({'error': 'Comment not found'}, status=404)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)