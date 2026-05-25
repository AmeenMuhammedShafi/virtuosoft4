# alerts/notifier.py

import json
from datetime import datetime


class Notifier:

    def __init__(

        self,

        enable_console=True
    ):

        self.enable_console = \
            enable_console

    # =====================================================
    # MAIN SEND
    # =====================================================

    def send(
        self,
        alert
    ):

        # =================================================
        # CONSOLE
        # =================================================

        if self.enable_console:

            self.console_notify(
                alert
            )

        # =================================================
        # FUTURE CHANNELS
        # =================================================
        #
        # self.telegram_notify(alert)
        # self.email_notify(alert)
        # self.sms_notify(alert)
        # self.webhook_notify(alert)
        #
        # ================================================

    # =====================================================
    # CONSOLE
    # =====================================================

    def console_notify(
        self,
        alert
    ):

        timestamp = \
            datetime.utcnow().isoformat()

        print("\n" + "=" * 60)

        print(
            "[SECURITY ALERT]"
        )

        print("=" * 60)

        print(
            f"TIME: "
            f"{timestamp}"
        )

        print(
            f"TYPE: "
            f"{alert['event_type']}"
        )

        print(
            f"SEVERITY: "
            f"{alert['severity']}"
        )

        print(
            f"MESSAGE: "
            f"{alert['message']}"
        )

        metadata = alert.get(
            "metadata",
            {}
        )

        if metadata:

            print(
                "METADATA:"
            )

            print(
                json.dumps(
                    metadata,
                    indent=2
                )
            )

        print("=" * 60 + "\n")

    # =====================================================
    # PLACEHOLDER CHANNELS
    # =====================================================

    def telegram_notify(
        self,
        alert
    ):

        # ================================================
        # FUTURE:
        #
        # Telegram Bot API
        #
        # ================================================

        pass

    def email_notify(
        self,
        alert
    ):

        # ================================================
        # FUTURE:
        #
        # SMTP / SES / SendGrid
        #
        # ================================================

        pass

    def sms_notify(
        self,
        alert
    ):

        # ================================================
        # FUTURE:
        #
        # Twilio / AWS SNS
        #
        # ================================================

        pass

    def webhook_notify(
        self,
        alert
    ):

        # ================================================
        # FUTURE:
        #
        # POST to external SOC
        #
        # ================================================

        pass