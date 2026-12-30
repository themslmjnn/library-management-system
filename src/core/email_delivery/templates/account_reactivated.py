import html

from src.core.config import Settings
from src.core.email_delivery.service import send_email


async def send_account_reactivated_email(to_email: str, settings: Settings) -> None:
    subject = "Your Avesto Library account has been reactivated"

    login_link = f"{settings.APP_URL}/login"

    html_body = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Your Avesto Library account has been reactivated</title>
        </head>
        <body style="
            margin: 0;
            padding: 32px 16px;
            background-color: #f3f4f6;
            font-family: Arial, Helvetica, sans-serif;
            color: #1f2937;
        ">
            <div style="
                max-width: 560px;
                margin: 0 auto;
                background-color: #ffffff;
                border-radius: 8px;
                padding: 32px;
            ">
                <h1 style="
                    margin: 0 0 24px;
                    font-size: 24px;
                    color: #111827;
                ">
                    Avesto Library
                </h1>

                <p style="margin: 0 0 16px;">
                    Dear Library Member,
                </p>

                <p style="margin: 0 0 16px;">
                    An administrator has reactivated your Avesto Library account.
                </p>

                <p style="margin: 0 0 24px;">
                    Your account is now active, and you can sign in and use
                    Avesto Library services available to your account.
                </p>

                <div style="
                    margin: 0 0 24px;
                    padding: 16px;
                    background-color: #eff6ff;
                    border-left: 4px solid #1d4ed8;
                    border-radius: 4px;
                ">
                    <p style="margin: 0;">
                        Your account has been restored and is available for use.
                    </p>
                </div>

                <div style="text-align: center; margin: 0 0 24px;">
                    <a
                        href="{html.escape(login_link, quote=True)}"
                        style="
                            display: inline-block;
                            padding: 12px 24px;
                            background-color: #1d4ed8;
                            color: #ffffff;
                            text-decoration: none;
                            border-radius: 6px;
                            font-weight: 600;
                        "
                    >
                        Sign In to Your Account
                    </a>
                </div>

                <p style="margin: 0 0 16px;">
                    If you did not expect your account to be reactivated,
                    please contact an Avesto Library administrator.
                </p>

                <p style="
                    margin: 32px 0 0;
                    padding-top: 16px;
                    border-top: 1px solid #e5e7eb;
                    font-size: 12px;
                    line-height: 1.5;
                    color: #6b7280;
                ">
                    This is an automated message from Avesto Library.
                    Please do not reply to this email.
                </p>
            </div>
        </body>
        </html>
    """

    await send_email(
        subject,
        to_email,
        html_body,
    )
