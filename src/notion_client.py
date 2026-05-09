import requests

class NotionClient:
    """
    Client to interact with Notion API to fetch data from 3 databases.
    """

    def __init__(self, notion_key):
        self.headers = {
            'Authorization': f"Bearer {notion_key}",
            'Content-Type': 'application/json',
            'Notion-Version': '2022-06-28'
        }

    def fetch_database(self, database_id):
        """
        Fetch all pages from a specific Notion database.

        Args:
            database_id (str): The ID of the Notion database.

        Returns:
            list: List of all page objects.
        """

        all_results = []
        next_cursor = None
        has_more = True

        while has_more:
            query_params = {
                "page_size": 100
            }
            if next_cursor:
                query_params["start_cursor"] = next_cursor

            response = requests.post(
                f'https://api.notion.com/v1/databases/{database_id}/query',
                json=query_params,
                headers=self.headers
            )
            response_data = response.json()
            all_results.extend(response_data.get('results', []))
            next_cursor = response_data.get('next_cursor')
            has_more = response_data.get('has_more', False)

        return all_results