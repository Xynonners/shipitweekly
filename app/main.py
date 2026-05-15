import re
from datetime import UTC, datetime

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.auth import SESSION_COOKIE, create_session_token, require_admin
from app.config import settings
from app.database import Base, engine, get_db
from app.emailer import send_digest
from app.models import Category, Subscriber, Summary, utc_now
from app.schemas import (
    CategoryRead,
    EmailPayload,
    LoginPayload,
    SummaryCreate,
    SummaryRead,
    SummaryUpdate,
)
from app.seed import seed_database

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = FastAPI(title=settings.app_name)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    with next(get_db()) as db:
        seed_database(db)


def validate_email(email: str) -> str:
    normalized = email.strip().lower()
    if not EMAIL_RE.match(normalized):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid email"
        )
    return normalized


def get_category_or_404(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


def summary_query(published_only: bool = True) -> Select[tuple[Summary]]:
    query = select(Summary).options(joinedload(Summary.category))
    if published_only:
        query = query.where(Summary.published.is_(True))
    return query.order_by(Summary.published_at.desc().nullslast(), Summary.created_at.desc())


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request, "index.html", {"app_name": settings.app_name}
    )


@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request, "admin.html", {"app_name": settings.app_name}
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/categories", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)))


@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)) -> dict[str, int]:
    summary_count = db.scalar(
        select(func.count()).select_from(Summary).where(Summary.published.is_(True))
    )
    subscriber_count = db.scalar(
        select(func.count()).select_from(Subscriber).where(Subscriber.active.is_(True))
    )
    return {
        "summaries": summary_count or 0,
        "subscribers": subscriber_count or 0,
    }


@app.get("/api/summaries/latest", response_model=SummaryRead | None)
def latest_summary(db: Session = Depends(get_db)) -> Summary | None:
    return db.scalars(summary_query(published_only=True).limit(1)).first()


@app.get("/api/summaries", response_model=list[SummaryRead])
def list_summaries(
    search: str = "",
    category: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Summary]:
    query = summary_query(published_only=True)
    if category:
        query = query.where(Summary.category_id == category)
    if search.strip():
        term = f"%{search.strip()}%"
        query = query.where(or_(Summary.title.ilike(term), Summary.content.ilike(term)))
    return list(db.scalars(query))


@app.get("/api/summaries/{summary_id}", response_model=SummaryRead)
def get_summary(summary_id: int, db: Session = Depends(get_db)) -> Summary:
    summary = db.scalars(
        summary_query(published_only=True).where(Summary.id == summary_id)
    ).first()
    if not summary:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Summary not found")
    return summary


@app.post("/api/subscriptions", status_code=status.HTTP_201_CREATED)
def subscribe(payload: EmailPayload, db: Session = Depends(get_db)) -> dict[str, str]:
    email = validate_email(payload.email)
    subscriber = db.scalar(select(Subscriber).where(Subscriber.email == email))
    if subscriber and subscriber.active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email is already subscribed"
        )
    if subscriber:
        subscriber.active = True
        subscriber.unsubscribed_at = None
    else:
        db.add(Subscriber(email=email, active=True))
    db.commit()
    return {"message": "Subscription active"}


@app.post("/api/unsubscribe")
def unsubscribe(payload: EmailPayload, db: Session = Depends(get_db)) -> dict[str, str]:
    email = validate_email(payload.email)
    subscriber = db.scalar(select(Subscriber).where(Subscriber.email == email))
    if not subscriber or not subscriber.active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Active subscription not found"
        )
    subscriber.active = False
    subscriber.unsubscribed_at = utc_now()
    db.commit()
    return {"message": "You have been unsubscribed"}


@app.post("/api/admin/login")
def admin_login(payload: LoginPayload, response: Response) -> dict[str, str]:
    if payload.username != settings.admin_username or payload.password != settings.admin_password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    response.set_cookie(
        SESSION_COOKIE,
        create_session_token(payload.username),
        max_age=8 * 60 * 60,
        httponly=True,
        samesite="lax",
    )
    return {"message": "Logged in"}


@app.post("/api/admin/logout")
def admin_logout(response: Response) -> dict[str, str]:
    response.delete_cookie(SESSION_COOKIE)
    return {"message": "Logged out"}


@app.get("/api/admin/me")
def admin_me(request: Request) -> dict[str, bool]:
    require_admin(request)
    return {"authenticated": True}


@app.get("/api/admin/summaries", response_model=list[SummaryRead])
def admin_list_summaries(request: Request, db: Session = Depends(get_db)) -> list[Summary]:
    require_admin(request)
    return list(db.scalars(summary_query(published_only=False)))


@app.post("/api/admin/summaries", response_model=SummaryRead, status_code=status.HTTP_201_CREATED)
def admin_create_summary(
    payload: SummaryCreate, request: Request, db: Session = Depends(get_db)
) -> Summary:
    require_admin(request)
    get_category_or_404(db, payload.category_id)
    now = datetime.now(UTC)
    summary = Summary(
        title=payload.title.strip(),
        content=payload.content.strip(),
        category_id=payload.category_id,
        published=payload.published,
        published_at=now if payload.published else None,
    )
    db.add(summary)
    db.commit()
    db.refresh(summary)
    return summary


@app.put("/api/admin/summaries/{summary_id}", response_model=SummaryRead)
def admin_update_summary(
    summary_id: int, payload: SummaryUpdate, request: Request, db: Session = Depends(get_db)
) -> Summary:
    require_admin(request)
    summary = db.get(Summary, summary_id)
    if not summary:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Summary not found")

    if payload.category_id is not None:
        get_category_or_404(db, payload.category_id)
        summary.category_id = payload.category_id
    if payload.title is not None:
        summary.title = payload.title.strip()
    if payload.content is not None:
        summary.content = payload.content.strip()
    if payload.published is not None:
        if payload.published and not summary.published:
            summary.published_at = utc_now()
        if not payload.published:
            summary.published_at = None
        summary.published = payload.published

    db.commit()
    db.refresh(summary)
    return summary


@app.delete("/api/admin/summaries/{summary_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_summary(
    summary_id: int, request: Request, db: Session = Depends(get_db)
) -> Response:
    require_admin(request)
    summary = db.get(Summary, summary_id)
    if not summary:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Summary not found")
    db.delete(summary)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/admin/digests/send")
def admin_send_digest(request: Request, db: Session = Depends(get_db)) -> dict[str, int | bool]:
    require_admin(request)
    summaries = list(db.scalars(summary_query(published_only=True).limit(3)))
    subscribers = list(db.scalars(select(Subscriber).where(Subscriber.active.is_(True))))
    return send_digest(subscribers, summaries)
