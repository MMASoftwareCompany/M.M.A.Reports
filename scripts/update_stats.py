

import json
import os
import urllib.request
from pathlib import Path

OWNER = "MMASoftwareCompany"
REPO = "M.M.A.Reports"

API = f"https://api.github.com/repos/{OWNER}/{REPO}"

TOKEN = os.environ["TRAFFIC_TOKEN"]

HEADERS = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
    "X-GitHub-Api-Version": "2022-11-28"
}


def github_get(url):
    request = urllib.request.Request(url, headers=HEADERS)

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


def get_views():
    data = github_get(f"{API}/traffic/views")

    return {
        "views_14_days": data["count"],
        "unique_visitors_14_days": data["uniques"]
    }


def get_downloads():
    total = 0
    releases = []
    page = 1

    while True:
        data = github_get(
            f"{API}/releases?per_page=100&page={page}"
        )

        if not data:
            break

        for release in data:
            release_downloads = 0

            for asset in release.get("assets", []):
                release_downloads += asset.get(
                    "download_count", 0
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

    return total, releases


def create_badge(filename, label, message):
    data = {
        "schemaVersion": 1,
        "label": label,
        "message": str(message),
        "color": "blue"
    }

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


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

    print("Statistics updated successfully.")
    print("Views:", views["views_14_days"])
    print("Downloads:", total_downloads)


if __name__ == "__main__":
    main()
