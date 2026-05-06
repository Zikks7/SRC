from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from jinja2 import Environment, PackageLoader, select_autoescape
from typing import Optional
import os

env = Environment(
    loader=PackageLoader("src","templates"),
    autoescape=select_autoescape()
)

async def render_template(template_name: str, context: Optional[dict]):
    template = env.get_template(template_name)
    return template.render(context)


async def send_email(subject:str, recipients:str, template_name:str, context:Optional[dict]):
    try:
        html = await render_template(template_name=template_name, context=context)
        config=ConnectionConfig(
            MAIL_USERNAME = os.getenv("MAIL_USERNAME"),
            MAIL_PASSWORD = os.getenv("MAIL_PASSWORD"),
            MAIL_PORT = int(os.getenv("MAIL_PORT")),
            MAIL_SERVER = os.getenv("MAIL_SERVER"),
            MAIL_FROM = os.getenv("MAIL_FROM"),
            MAIL_STARTTLS = True,
            MAIL_SSL_TLS = False,
            USE_CREDENTIALS = True
        )

        message = MessageSchema(
            subject = subject,
            recipients = [recipients],
            subtype = MessageType.html,
            body = html
        )

        fm = FastMail(config)
        await fm.send_message(message)
    except Exception as e:
        raise Exception(f"An error occurred while sending the email: {str(e)}")