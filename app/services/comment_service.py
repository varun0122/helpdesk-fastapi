from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.schemas.comment import CommentCreate


def create_comment(
    db: Session,
    ticket_id: int,
    user_id: int,
    comment_data: CommentCreate,
) -> Comment:
    comment = Comment(
        ticket_id=ticket_id,
        user_id=user_id,
        message=comment_data.message,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_comments_for_ticket(db: Session, ticket_id: int) -> list[Comment]:
    return (
        db.query(Comment)
        .filter(Comment.ticket_id == ticket_id)
        .order_by(Comment.id.asc())
        .all()
    )