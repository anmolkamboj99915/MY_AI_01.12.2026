7. Access the blog at `http://127.0.0.1:8000/` and admin interface at `http://127.0.0.1:8000/admin/`

Features
--------

- **Posts**: Create, read, update, and delete blog posts
- **Categories**: Organize posts by categories
- **Comments**: Allow users to comment on posts
- **User Authentication**: Secure access to admin interface

Models
------

### Post
- `title`: CharField
- `content`: TextField
- `created_at`: DateTimeField (auto_now_add=True)
- `updated_at`: DateTimeField (auto_now=True)
- `author`: ForeignKey to User
- `categories`: ManyToManyField to Category

### Category
- `name`: CharField
- `slug`: SlugField

### Comment
- `post`: ForeignKey to Post
- `author`: ForeignKey to User
- `content`: TextField
- `created_at`: DateTimeField (auto_now_add=True)
- `active`: BooleanField (default=True)

Views
-----

- `PostListView`: Display all blog posts
- `PostDetailView`: Display a single blog post with comments
- `PostCreateView`: Create a new blog post
- `PostUpdateView`: Update an existing blog post
- `PostDeleteView`: Delete a blog post
- `CommentCreateView`: Add a comment to a post

Templates
---------

- `base.html`: Base template for all pages
- `post_list.html`: List all blog posts
- `post_detail.html`: Display a single blog post
- `post_form.html`: Form for creating/updating posts
- `index.html`: Home page

Testing
-------

Run tests with: