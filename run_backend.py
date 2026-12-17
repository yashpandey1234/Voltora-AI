from dotenv import load_dotenv
load_dotenv()
from config.constants import ORM_DATABASE_PATH
from metermind.api.application_factory import build_application
app = build_application(ORM_DATABASE_PATH)
