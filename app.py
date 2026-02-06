import streamlit as st
import requests
import pandas as pd
from datetime import datetime


API_URL = "https://api-web.nhle.com/v1/standings/now"


def fetch_nhl_standings() -> pd.DataFrame:
    """
    Fetch current NHL standings from the public NHL API and
    return a processed pandas DataFrame with the required stats.
    """
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()  # Raise an HTTPError for bad responses

        data = response.json()
        standings = data.get("standings", [])

        records = []
        for team in standings:
            team_name_info = team.get("teamName", {})
            team_name = team_name_info.get("default", "Unknown Team")

            games_played = team.get("gamesPlayed", 0)
            goals_for = team.get("goalFor", 0)
            goals_against = team.get("goalAgainst", 0)

            # Safely compute averages, avoiding division by zero
            if games_played > 0:
                avg_goals_for = round(goals_for / games_played, 2)
                avg_goals_against = round(goals_against / games_played, 2)
            else:
                avg_goals_for = 0.00
                avg_goals_against = 0.00

            records.append(
                {
                    "Team": team_name,
                    "Matches Played": games_played,
                    "Goals Scored": goals_for,
                    "Goals Conceded": goals_against,
                    "Avg Goals Scored/Game": avg_goals_for,
                    "Avg Goals Conceded/Game": avg_goals_against,
                }
            )

        # Create DataFrame and sort alphabetically by Team name
        df = pd.DataFrame(records)
        if not df.empty:
            df = df.sort_values(by="Team").reset_index(drop=True)

        return df

    except requests.RequestException:
        # Network-related or HTTP-related error
        st.error("Unable to fetch NHL stats. Please try again later.")
        return pd.DataFrame()
    except ValueError:
        # JSON decoding error
        st.error("Received invalid data from NHL API. Please try again later.")
        return pd.DataFrame()
    except Exception:
        # Catch-all for any unexpected issues
        st.error("An unexpected error occurred while fetching NHL stats.")
        return pd.DataFrame()


def main():
    # Basic page configuration
    st.set_page_config(
        page_title="NHL Team Stats - Current Season",
        layout="wide",
    )

    st.title("NHL Team Stats - Current Season")

    # Fetch data and display last updated time
    last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.write(f"Data fetched live from NHL API. Last updated: **{last_updated}**")

    df = fetch_nhl_standings()

    if df.empty:
        # Error messages are already shown in fetch_nhl_standings
        st.info("No data available to display at the moment.")
        return

    # Display interactive table
    st.dataframe(df, use_container_width=True)


if __name__ == "__main__":
    main()
