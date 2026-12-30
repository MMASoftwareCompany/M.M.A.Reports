
import json
import os
import urllib.request
from pathlib import Path

OWNER = "MMASoftwareCompany"
REPO = "M.M.A.Reports"

API = f"https://api.github.com/repos/{OWNER}/{REPO}"

TRAFFIC_TOKEN = os.environ["TRAFFIC_TOKEN"]
GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]

def github_get(url, token):

    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "Cache-Control": "no-cache"
    }

    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))

def get_views():

    data = github_get(
        f"{API}/traffic/views",
        TRAFFIC_TOKEN
    )

    return {
        "views_14_days": data["count"],
        "unique_visitors_14_days": data["uniques"]
    }

def get_downloads():

    total = 0
    releases = []
    page = 1

    print("\nChecking release downloads:\n")

    while True:

        data = github_get(
            f"{API}/releases?per_page=100&page={page}",
            GITHUB_TOKEN
        )

        if not data:
            break

        for release in data:

            release_downloads = 0

            print("Release:", release["tag_name"])

            for asset in release.get("assets", []):

                asset_id = asset["id"]

                asset_data = github_get(
                    f"{API}/releases/assets/{asset_id}",
                    GITHUB_TOKEN
                )

                downloads = asset_data.get(
                    "download_count", 0
                )

                release_downloads += downloads

                print(
                    "  ",
                    asset["name"],
                    "=",
                    downloads
                )

            print(
                "  Release Total:",
                release_downloads
            )

            total += release_downloads

            releases.append({
                "tag": release["tag_name"],
                "name": release["name"],
                "downloads": release_downloads
            })

        if len(data) < 100:
            break

        page += 1

    print("\nTOTAL DOWNLOADS:", total)

    return total, releases

def create_badge(filename, label, message):

    data = {
        "schemaVersion": 1,
        "label": label,
        "message": str(message),
        "color": "blue"
    }

    with open(filename, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

def create_dashboard(filename, views, downloads):

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
    width="760" height="86" viewBox="0 0 760 86">

    <rect x="0" y="0" width="367" height="86"
          rx="14" fill="#193F35"/>

    <rect x="375" y="0" width="383" height="86"
          rx="14" fill="#192F50"/>

    <!-- Downloads Icon -->
    <g transform="translate(339,20)"
       fill="none" stroke="#A8E8D0"
       stroke-width="1.8" stroke-linecap="round"
       stroke-linejoin="round">
        <path d="M10 1 V13"/>
        <path d="M5 8 L10 13 L15 8"/>
        <path d="M3 15 V17 H17 V15"/>
    </g>

    <!-- Downloads Title -->
    <text x="329" y="31"
          text-anchor="end"
          font-family="Arial, sans-serif"
          font-size="11"
          fill="#D5E9E1">
        TOTAL DOWNLOADS
    </text>

    <!-- Downloads Value -->
    <text x="354" y="68"
          text-anchor="end"
          font-family="Arial, sans-serif"
          font-size="25"
          font-weight="bold"
          fill="#FFFFFF">
        {downloads:,}
    </text>

    <!-- Views Icon -->
    <g transform="translate(712,20)"
       fill="none" stroke="#AFC8F5"
       stroke-width="1.8" stroke-linecap="round"
       stroke-linejoin="round">
        <path d="M1 9 C5 1, 15 1, 19 9
                 C15 17, 5 17, 1 9 Z"/>
        <circle cx="10" cy="9" r="3"/>
    </g>

    <!-- Views Title -->
    <text x="701" y="31"
          text-anchor="end"
          font-family="Arial, sans-serif"
          font-size="11"
          fill="#D5E0F3">
        VIEWS · 14 DAYS
    </text>

    <!-- Views Value -->
    <text x="740" y="68"
          text-anchor="end"
          font-family="Arial, sans-serif"
          font-size="25"
          font-weight="bold"
          fill="#FFFFFF">
        {views:,}
    </text>

    </svg>'''

    with open(filename, "w", encoding="utf-8") as file:
        file.write(svg)

def main():

    output = Path("stats")
    output.mkdir(exist_ok=True)

    views = get_views()

    total_downloads, releases = get_downloads()

    statistics = {
        "views": views,
        "total_downloads": total_downloads,
        "releases": releases
    }

    with open(
        output / "statistics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            statistics,
            file,
            ensure_ascii=False,
            indent=2
        )

    create_badge(
        output / "views.json",
        "Views (14 days)",
        views["views_14_days"]
    )

    create_badge(
        output / "downloads.json",
        "Downloads",
        total_downloads
    )

    create_dashboard(
        output / "dashboard.svg",
        views["views_14_days"],
        total_downloads
    )

    print("\nStatistics updated successfully.")
    print("Views:", views["views_14_days"])
    print("Downloads:", total_downloads)

if __name__ == "__main__":
    main()
