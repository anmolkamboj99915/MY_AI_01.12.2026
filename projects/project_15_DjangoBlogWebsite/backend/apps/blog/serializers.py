from rest_framework import serializers
from ..models import Post, Comment

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'post', 'author', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'post': {'required': True},
            'author': {'required': True},
            'content': {'required': True, 'min_length': 1}
        }

    def validate_content(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Comment must be at least 10 characters long.")
        return value

class PostSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    author = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Post
        fields = ['id', 'title', 'content', 'author', 'status', 'created_at', 'updated_at', 'comments']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at', 'comments']
        extra_kwargs = {
            'title': {'required': True, 'min_length': 5, 'max_length': 200},
            'content': {'required': True, 'min_length': 10},
            'status': {'required': True}
        }

    def validate_title(self, value):
        if Post.objects.filter(title__iexact=value).exists():
            raise serializers.ValidationError("A post with this title already exists.")
        return value

    def validate(self, data):
        if data.get('status') == 'published' and not data.get('content'):
            raise serializers.ValidationError("Published posts must have content.")
        return data

class UserSerializer(serializers.ModelSerializer):
    posts = PostSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'posts']
        read_only_fields = ['id', 'posts']