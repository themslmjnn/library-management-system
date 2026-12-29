import html

from src.core.config import Settings
from src.core.email_delivery.service import send_email


async def send_account_created_notification(
    email: str, settings: Settings
) -> tuple[str, str]:
    login_link = f"{settings.APP_URL}/login"

    subject = "Your Avesto Library account has been created"

    html_body = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta
                name="viewport"
                content="width=device-width, initial-scale=1.0"
            >
            <title>Your Avesto Library account has been created</title>
        </head>

        <body
            style="
                margin: 0;
                padding: 0;
                background-color: #f5f7fa;
                color: #374151;
                font-family: Arial, Helvetica, sans-serif;
            "
        >
            <div style="padding: 40px 20px;">
                <div
                    style="
                        max-width: 560px;
                        margin: 0 auto;
                        background-color: #ffffff;
                        border-radius: 10px;
                        padding: 40px;
                        box-sizing: border-box;
                    "
                >
                    <div
                        style="
                            margin-bottom: 32px;
                            padding-bottom: 20px;
                            border-bottom: 1px solid #e5e7eb;
                        "
                    >
                        <div
                            style="
                                color: #1f2937;
                                font-size: 20px;
                                font-weight: bold;
                                line-height: 1.4;
                            "
                        >
                            Avesto Library
                        </div>
                    </div>

                    <h1
                        style="
                            margin: 0 0 24px;
                            color: #1f2937;
                            font-size: 22px;
                            line-height: 1.3;
                        "
                    >
                        Your account has been created
                    </h1>

                    <p
                        style="
                            margin: 0 0 16px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        Dear Library Member,
                    </p>

                    <p
                        style="
                            margin: 0 0 16px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        Your account at <strong>Avesto Library</strong> has
                        been successfully created.
                    </p>

                    <p
                        style="
                            margin: 0 0 8px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        Your registered email address is:
                    </p>

                    <div
                        style="
                            display: inline-block;
                            margin-bottom: 24px;
                            padding: 10px 14px;
                            background-color: #f3f4f6;
                            border-radius: 6px;
                            color: #374151;
                            font-size: 14px;
                        "
                    >
                        {html.escape(email)}
                    </div>

                    <p
                        style="
                            margin: 0 0 16px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        You may now sign in to your Avesto Library account
                        using your registered email address and password.
                    </p>

                    <div
                        style="
                            margin: 32px 0;
                            text-align: center;
                        "
                    >
                        <a
                            href="{html.escape(login_link, quote=True)}"
                            style="
                                display: inline-block;
                                padding: 13px 26px;
                                background-color: #2563eb;
                                border-radius: 6px;
                                color: #ffffff;
                                font-size: 15px;
                                font-weight: bold;
                                text-decoration: none;
                            "
                        >
                            Sign in to your account
                        </a>
                    </div>

                    <div
                        style="
                            margin-top: 24px;
                            padding-top: 20px;
                            border-top: 1px solid #e5e7eb;
                        "
                    >
                        <p
                            style="
                                margin: 0;
                                color: #9ca3af;
                                font-size: 13px;
                                line-height: 1.6;
                            "
                        >
                            If you did not expect your Avesto Library account
                            to be created, please contact the library
                            administration.
                        </p>
                    </div>
                </div>

                <p
                    style="
                        margin: 20px 0 0;
                        color: #9ca3af;
                        font-size: 12px;
                        line-height: 1.5;
                        text-align: center;
                    "
                >
                    This is an automated message from Avesto Library.
                    Please do not reply to this email.
                </p>
            </div>
        </body>
        </html>
    """

    await send_email(
        subject,
        email,
        html_body,
    )
