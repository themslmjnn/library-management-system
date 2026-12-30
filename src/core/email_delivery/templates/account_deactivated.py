from src.core.email_delivery.service import send_email


async def send_account_deactivated_email(to_email: str) -> None:
    subject = "Your Avesto Library account has been deactivated"

    html_body = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta
                name="viewport"
                content="width=device-width, initial-scale=1.0"
            >
            <title>Your Avesto Library account has been deactivated</title>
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
                        Your Account Has Been Deactivated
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
                        An administrator has deactivated your
                        <strong>Avesto Library</strong> account.
                    </p>

                    <p
                        style="
                            margin: 0 0 16px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        While your account is deactivated, you will not be
                        able to sign in or use Avesto Library services that
                        require an active account.
                    </p>

                    <div
                        style="
                            margin: 24px 0;
                            padding: 16px 18px;
                            background-color: #f9fafb;
                            border: 1px solid #e5e7eb;
                            border-radius: 8px;
                        "
                    >
                        <p
                            style="
                                margin: 0;
                                color: #374151;
                                font-size: 14px;
                                line-height: 1.6;
                            "
                        >
                            Your account will remain unavailable until it is
                            reactivated by an authorized Avesto Library
                            administrator.
                        </p>
                    </div>

                    <p
                        style="
                            margin: 0;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        If you believe your account was deactivated in error
                        or require further information, please contact the
                        Avesto Library administration.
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
                            This is an automated notification regarding the
                            status of your Avesto Library account.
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
        to_email,
        html_body,
    )
