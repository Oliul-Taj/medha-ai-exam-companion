from app.core.web import create_app
from app.routers import study, teach
from app.seed import seed

app = create_app("Exam practice for SSC, HSC and O Level: adaptive practice, rubric marking with teacher review, a grounded tutor and virtual labs.", [study.router, teach.router], seed)
