from src.config import Config
from src.notion_client import NotionClient
from src.data_processor import DataProcessor
from src.email_service import EmailService
from src.calendar_service import CalendarService
from src.auth_manager import AuthManager
from src.logger_manager import LoggerManager
from datetime import datetime

def main():

    # Initialize logger
    logger_manager = LoggerManager()
    logger = logger_manager.get_logger()
    logger.info("Application started.")

    current_date = datetime.now().date()
    logger.info(f"Date set to {current_date.strftime('%Y-%m-%d')}")

    config = Config()
    auth_manager = AuthManager(config)
    notion_client = NotionClient(config.NOTION_KEY)
    data_processor = DataProcessor()
    email_service = EmailService(auth_manager)
    calendar_service = CalendarService(auth_manager)

    # Fetch DSA data
    logger.info("Fetching DSA problems from Notion...")
    dsa_pages = notion_client.fetch_database(config.DSA_DATABASE_ID)
    dsa_data = data_processor.process_dsa_data(dsa_pages)
    dsa_filtered = data_processor.filter_data_by_date(dsa_data, current_date)
    logger.info(f"Found {len(dsa_filtered)} DSA problems for today.")

    # Fetch Aptitude data
    logger.info("Fetching Aptitude questions from Notion...")
    aptitude_pages = notion_client.fetch_database(config.APTITUDE_DATABASE_ID)
    aptitude_data = data_processor.process_aptitude_data(aptitude_pages)
    aptitude_filtered = data_processor.filter_data_by_date(aptitude_data, current_date)
    logger.info(f"Found {len(aptitude_filtered)} Aptitude questions for today.")

    # Fetch Core CS data
    logger.info("Fetching Core CS questions from Notion...")
    corecs_pages = notion_client.fetch_database(config.CORECS_DATABASE_ID)
    corecs_data = data_processor.process_corecs_data(corecs_pages)
    corecs_filtered = data_processor.filter_data_by_date(corecs_data, current_date)
    logger.info(f"Found {len(corecs_filtered)} Core CS questions for today.")

    # Check if anything to send
    if not dsa_filtered.empty or not aptitude_filtered.empty or not corecs_filtered.empty:

        # Format and send email
        email_body = data_processor.format_email_body(
            dsa_filtered, aptitude_filtered, corecs_filtered)

        sender = config.EMAIL_ID
        subject = f"Placement Prep Reminder - {current_date.strftime('%Y-%m-%d')}"
        logger.info("Sending email...")
        email_service.send_email(
            sender, config.EMAIL_ID, subject, email_body)

        # Add calendar events for DSA
        if not dsa_filtered.empty:
            logger.info("Adding DSA events to calendar...")
            for _, row in dsa_filtered.iterrows():
                calendar_service.add_event(
                    row['Problem Title'], row['URL'])

        # Add calendar events for Aptitude
        if not aptitude_filtered.empty:
            logger.info("Adding Aptitude events to calendar...")
            for _, row in aptitude_filtered.iterrows():
                calendar_service.add_event(
                    row['Question'], "Aptitude Question")

        # Add calendar events for Core CS
        if not corecs_filtered.empty:
            logger.info("Adding Core CS events to calendar...")
            for _, row in corecs_filtered.iterrows():
                calendar_service.add_event(
                    row['Question'], "Core CS Question")

    else:
        logger.info(f"No reminders for {current_date.strftime('%Y-%m-%d')}.")

if __name__ == "__main__":
    main()