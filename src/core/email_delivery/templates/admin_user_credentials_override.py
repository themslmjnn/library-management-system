import html

from src.core.config import Settings

_CREDENTIAL_FIELD_NAMES = {
    "username": "Username",
    "email": "Email address",
    "phone_number": "Phone number",
}


def build_admin_credentials_override_email(
    changed_values: dict[str, tuple[str, str]],
    settings: Settings,
) -> tuple[str, str]:
    login_link = f"{settings.APP_URL}/login"

    changes_html = "".join(
        f"""
        <tr>
            <td
                style="
                    padding: 12px 14px;
                    border-bottom: 1px solid #e5e7eb;
                    color: #374151;
                    font-size: 14px;
                    font-weight: 600;
                "
            >
                {html.escape(_CREDENTIAL_FIELD_NAMES[field])}
            </td>

            <td
                style="
                    padding: 12px 14px;
                    border-bottom: 1px solid #e5e7eb;
                    color: #6b7280;
                    font-size: 14px;
                    word-break: break-word;
                "
            >
                {html.escape(old_value)}
            </td>

            <td
                style="
                    padding: 12px 14px;
                    border-bottom: 1px solid #e5e7eb;
                    color: #1f2937;
                    font-size: 14px;
                    word-break: break-word;
                "
            >
                {html.escape(new_value)}
            </td>
        </tr>
        """
        for field, (old_value, new_value) in changed_values.items()
    )

    subject = "Your Avesto Library account information has been updated"

    html_body = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta
                name="viewport"
                content="width=device-width, initial-scale=1.0"
            >
            <title>Your Avesto Library account information has been updated</title>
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
                    "
                >
                    <div
                        style="
                            margin-bottom: 32px;
                            padding-bottom: 20px;
                            border-bottom: 1px solid #e5e7eb;
                            color: #1f2937;
                            font-size: 20px;
                            font-weight: bold;
                        "
                    >
                        Avesto Library
                    </div>

                    <h1
                        style="
                            margin: 0 0 24px;
                            color: #1f2937;
                            font-size: 22px;
                        "
                    >
                        Your Account Information Has Been Updated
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
                            margin: 0 0 24px;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        An administrator has updated your account information
                        in the <strong>Avesto Library</strong> system.
                    </p>

                    <table
                        role="presentation"
                        width="100%"
                        cellpadding="0"
                        cellspacing="0"
                        style="
                            width: 100%;
                            border: 1px solid #e5e7eb;
                            border-radius: 8px;
                            border-collapse: separate;
                            overflow: hidden;
                        "
                    >
                        <thead>
                            <tr style="background-color: #f9fafb;">
                                <th
                                    align="left"
                                    style="
                                        padding: 12px 14px;
                                        color: #374151;
                                        font-size: 13px;
                                    "
                                >
                                    Field
                                </th>
                                <th
                                    align="left"
                                    style="
                                        padding: 12px 14px;
                                        color: #374151;
                                        font-size: 13px;
                                    "
                                >
                                    Previous Value
                                </th>
                                <th
                                    align="left"
                                    style="
                                        padding: 12px 14px;
                                        color: #374151;
                                        font-size: 13px;
                                    "
                                >
                                    New Value
                                </th>
                            </tr>
                        </thead>

                        <tbody>
                            {changes_html}
                        </tbody>
                    </table>

                    <p
                        style="
                            margin: 24px 0 0;
                            font-size: 15px;
                            line-height: 1.6;
                        "
                    >
                        Please sign in to your account to verify that the
                        updated information is correct.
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
                            Sign In to Your Account
                        </a>
                    </div>

                    <p
                        style="
                            margin: 24px 0 0;
                            padding-top: 20px;
                            border-top: 1px solid #e5e7eb;
                            color: #9ca3af;
                            font-size: 13px;
                            line-height: 1.6;
                        "
                    >
                        If you did not expect these changes or believe they
                        were made in error, please contact the Avesto Library
                        administration immediately.
                    </p>
                </div>

                <p
                    style="
                        margin: 20px 0 0;
                        color: #9ca3af;
                        font-size: 12px;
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
