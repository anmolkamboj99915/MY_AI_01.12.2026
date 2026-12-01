import React from 'react';
import { Link } from 'react-router-dom';
import PropTypes from 'prop-types';

const PostCard = ({ post }) => {
  if (!post) {
    return <div className="post-card">No post data available</div>;
  }

  return (
    <div className="post-card">
      <div className="post-header">
        <h3 className="post-title">
          <Link to={`/posts/${post.id}`}>{post.title}</Link>
        </h3>
        <span className="post-date">
          {new Date(post.created_at).toLocaleDateString()}
        </span>
      </div>
      <div className="post-excerpt">
        {post.excerpt || 'No excerpt available'}
      </div>
      <div className="post-footer">
        <span className="post-author">By {post.author?.username || 'Unknown'}</span>
        <Link to={`/posts/${post.id}`} className="read-more">
          Read More
        </Link>
      </div>
    </div>
  );
};

PostCard.propTypes = {
  post: PropTypes.shape({
    id: PropTypes.number.isRequired,
    title: PropTypes.string.isRequired,
    excerpt: PropTypes.string,
    created_at: PropTypes.string.isRequired,
    author: PropTypes.shape({
      username: PropTypes.string.isRequired,
    }),
  }).isRequired,
};

export default PostCard;