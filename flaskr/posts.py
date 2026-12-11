"""Read-side queries for posts. The views in blog.py call these."""

POST_COLUMNS = (
    "p.id, p.title, p.body, p.created, p.author_id, u.username,"
    " (SELECT COUNT(*) FROM comment c WHERE c.post_id = p.id) AS comment_count,"
    " (SELECT COUNT(*) FROM post_like l WHERE l.post_id = p.id) AS like_count"
)


def _search_filter(q):
    """WHERE clause and arguments for a search on title, body or author; none if q is blank."""
    if not q:
        return "", ()
    # treat %, _ and \ as plain characters, not LIKE wildcards
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped}%"
    where = (
        " WHERE p.title LIKE ? ESCAPE '\\'"
        " OR p.body LIKE ? ESCAPE '\\'"
        " OR u.username LIKE ? ESCAPE '\\'"
    )
    return where, (pattern, pattern, pattern)


def count_posts(db, q=""):
    where, args = _search_filter(q)
    return db.execute(
        "SELECT COUNT(*) FROM post p JOIN user u ON p.author_id = u.id" + where, args
    ).fetchone()[0]


def list_posts(db, limit, offset, q=""):
    """Posts for one page, newest first, with their comment and like counts."""
    where, args = _search_filter(q)
    return db.execute(
        f"SELECT {POST_COLUMNS}"
        " FROM post p JOIN user u ON p.author_id = u.id"
        + where +
        " ORDER BY p.created DESC, p.id DESC"
        " LIMIT ? OFFSET ?",
        (*args, limit, offset),
    ).fetchall()


def get_post_row(db, id):
    """One post with its author and counts, or None."""
    return db.execute(
        f"SELECT {POST_COLUMNS}"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE p.id = ?",
        (id,),
    ).fetchone()


def list_comments(db, post_id):
    return db.execute(
        "SELECT c.id, c.body, c.created, c.author_id, u.username"
        " FROM comment c JOIN user u ON c.author_id = u.id"
        " WHERE c.post_id = ? ORDER BY c.created, c.id",
        (post_id,),
    ).fetchall()
