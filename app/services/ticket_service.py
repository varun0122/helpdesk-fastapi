from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketUpdate


def create_ticket(db: Session, ticket_data: TicketCreate, current_user_id: int) -> Ticket:
    ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority.value,
        status="open",
        created_by=current_user_id,
        assigned_to=None,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def get_tickets_for_user(
    db: Session,
    current_user_id: int,
    skip: int = 0,
    limit: int = 10,
) -> list[Ticket]:
    return (
        db.query(Ticket)
        .filter(Ticket.created_by == current_user_id)
        .order_by(Ticket.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_ticket_by_id(db: Session, ticket_id: int) -> Ticket | None:
    return db.query(Ticket).filter(Ticket.id == ticket_id).first()


def update_ticket(db: Session, ticket: Ticket, ticket_data: TicketUpdate) -> Ticket:
    if ticket_data.title is not None:
        ticket.title = ticket_data.title

    if ticket_data.description is not None:
        ticket.description = ticket_data.description

    if ticket_data.priority is not None:
        ticket.priority = ticket_data.priority.value

    db.commit()
    db.refresh(ticket)
    return ticket