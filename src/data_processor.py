import pandas as pd
from datetime import datetime, timedelta


class DataProcessor:
    """
    Data processor to handle DSA, Aptitude and Core CS data.
    """

    def process_dsa_data(self, notion_pages):
        """
        Process DSA pages from Notion.
        """
        df = pd.DataFrame(notion_pages)
        print("Total DSA problems:", len(df))

        return pd.DataFrame({
            "Date": df["properties"].apply(
                lambda x: x["Date"]["date"]["start"]
                if x["Date"] and x["Date"]["date"] else None),
            "Problem Title": df["properties"].apply(
                lambda x: x["Problem Title"]["title"][0]["text"]["content"]
                if x["Problem Title"] and x["Problem Title"]["title"] else None),
            "URL": df["url"]
        })

    def process_aptitude_data(self, notion_pages):
        """
        Process Aptitude pages from Notion.
        """
        df = pd.DataFrame(notion_pages)
        print("Total Aptitude questions:", len(df))

        return pd.DataFrame({
            "Date": df["properties"].apply(
                lambda x: x["Date"]["date"]["start"]
                if x["Date"] and x["Date"]["date"] else None),
            "Question": df["properties"].apply(
                lambda x: x["Question"]["title"][0]["text"]["content"]
                if x["Question"] and x["Question"]["title"] else None),
            "Topic": df["properties"].apply(
                lambda x: x["Topic"]["select"]["name"]
                if x["Topic"] and x["Topic"]["select"] else None),
        })

    def process_corecs_data(self, notion_pages):
        """
        Process Core CS pages from Notion.
        """
        df = pd.DataFrame(notion_pages)
        print("Total Core CS questions:", len(df))

        return pd.DataFrame({
            "Date": df["properties"].apply(
                lambda x: x["Date"]["date"]["start"]
                if x["Date"] and x["Date"]["date"] else None),
            "Question": df["properties"].apply(
                lambda x: x["Question"]["title"][0]["text"]["content"]
                if x["Question"] and x["Question"]["title"] else None),
            "Topic": df["properties"].apply(
                lambda x: x["Topic"]["select"]["name"]
                if x["Topic"] and x["Topic"]["select"] else None),
        })

    def filter_data_by_date(self, df, current_date=None):
        """
        Filter questions based on spaced repetition intervals.
        """
        df['Date'] = pd.to_datetime(df['Date'])
        if current_date is None:
            current_date = datetime.now().date()
        else:
            current_date = pd.to_datetime(current_date).date()

        date_ranges = [0, 2, 7, 14, 30]
        return df[df['Date'].dt.date.isin(
            [current_date - timedelta(days=d) for d in date_ranges]
        )]

    def format_email_body(self, dsa_df, aptitude_df, corecs_df):
        """
        Format the complete email body with all 3 sections.
        """
        email_body = ""

        # DSA Section
        if not dsa_df.empty:
            email_body += "=" * 40 + "\n"
            email_body += "DSA PROBLEMS\n"
            email_body += "=" * 40 + "\n\n"
            for idx, row in dsa_df.iterrows():
                email_body += f"{idx + 1}. {row['Problem Title']}\n"
                email_body += f"   URL: {row['URL']}\n\n"

        # Aptitude Section
        if not aptitude_df.empty:
            email_body += "=" * 40 + "\n"
            email_body += "APTITUDE QUESTIONS\n"
            email_body += "=" * 40 + "\n\n"
            for topic, group in aptitude_df.groupby('Topic'):
                email_body += f"Topic: {topic}\n"
                email_body += "-" * 20 + "\n"
                for idx, row in group.iterrows():
                    email_body += f"{idx + 1}. {row['Question']}\n\n"

        # Core CS Section
        if not corecs_df.empty:
            email_body += "=" * 40 + "\n"
            email_body += "CORE CS QUESTIONS\n"
            email_body += "=" * 40 + "\n\n"
            for topic, group in corecs_df.groupby('Topic'):
                email_body += f"Topic: {topic}\n"
                email_body += "-" * 20 + "\n"
                for idx, row in group.iterrows():
                    email_body += f"{idx + 1}. {row['Question']}\n\n"

        return email_body