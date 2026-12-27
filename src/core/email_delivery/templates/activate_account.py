import html

from src.core.config import Settings


def build_activate_account_email(
    email: str,
    raw_activation_token: str,
    settings: Settings,
) -> tuple[str, str]:
    activation_link = f"{settings.APP_URL}/activate?token={raw_activation_token}"

    subject = "Activate your Avesto account"

    html_body = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta
                name="viewport"
                content="width=device-width, initial-scale=1.0"
            >
            <title>Activate your Avesto account</title>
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
                        Activate your library account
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
                        A library administrator has created an account for
                        you at <strong>Avesto Library</strong>.
                    </p>

                    <p
                        style="
                            margin: 0 0 16px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        To complete your account setup, please activate your
                        account and create a password using the button below.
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

                    <div
                        style="
                            margin: 32px 0;
                            text-align: center;
                        "
                    >
                        <a
                            href="{html.escape(activation_link, quote=True)}"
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
                            Activate account
                        </a>
                    </div>

                    <p
                        style="
                            margin: 0 0 12px;
                            color: #6b7280;
                            font-size: 14px;
                            line-height: 1.6;
                        "
                    >
                        For security purposes, this activation link will
                        expire in
                        <strong>
                            {settings.ACTIVATION_TOKEN_EXPIRES_HOURS} hours
                        </strong>.
                    </p>

                    <p
                        style="
                            margin: 0 0 12px;
                            color: #6b7280;
                            font-size: 14px;
                            line-height: 1.6;
                        "
                    >
                        If the link has expired, please contact the
                        Avesto Library administration for assistance.
                    </p>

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
                            If you did not expect to receive this email,
                            please disregard it. No further action is
                            required.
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

    return subject, html_body
