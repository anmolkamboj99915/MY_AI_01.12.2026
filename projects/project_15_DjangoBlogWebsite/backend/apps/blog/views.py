from django.http import JsonResponse
from django.views import View
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from .models import Post, Comment
from .serializers import PostSerializer, CommentSerializer
import json

@method_decorator(require_http_methods(["GET"]), name='dispatch')
class PostListView(View):
    def get(self, request):
        posts = Post.objects.all().order_by('-created_at')
        serializer = PostSerializer(posts, many=True)
        return JsonResponse(serializer.data, safe=False)

@method_decorator(require_http_methods(["POST"]), name='dispatch')
class PostCreateView(LoginRequiredMixin, View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            serializer = PostSerializer(data=data)
            if serializer.is_valid():
                serializer.save(author=request.user)
                return JsonResponse(serializer.data, status=201)
            return JsonResponse(serializer.errors, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)

@method_decorator(require_http_methods(["GET", "PUT", "DELETE"]), name='dispatch')
class PostDetailView(LoginRequiredMixin, View):
    def get(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        serializer = PostSerializer(post)
        return JsonResponse(serializer.data)

    def put(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        if post.author != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)

        try:
            data = json.loads(request.body)
            serializer = PostSerializer(post, data=data)
            if serializer.is_valid():
                serializer.save()
                return JsonResponse(serializer.data)
            return JsonResponse(serializer.errors, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)

    def delete(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        if post.author != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        post.delete()
        return JsonResponse({'message': 'Post deleted successfully'}, status=204)

@method_decorator(require_http_methods(["POST"]), name='dispatch')
class CommentCreateView(LoginRequiredMixin, View):
    def post(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        try:
            data = json.loads(request.body)
            data['post'] = post_id
            serializer = CommentSerializer(data=data)
            if serializer.is_valid():
                serializer.save(author=request.user)
                return JsonResponse(serializer.data, status=201)
            return JsonResponse(serializer.errors, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except ValidationError as e:
            return JsonResponse({'error': str(e)}, status=400)

@method_decorator(require_http_methods(["DELETE"]), name='dispatch')
class CommentDeleteView(LoginRequiredMixin, View):
    def delete(self, request, comment_id):
        comment = get_object_or_404(Comment, pk=comment_id)
        if comment.author != request.user:
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        comment.delete()
        return JsonResponse({'message': 'Comment deleted successfully'}, status=204)