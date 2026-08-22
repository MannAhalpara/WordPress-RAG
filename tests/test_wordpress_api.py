import html
import sys
import requests

API_URL = "http://wordpress-rag.local/wp-json/wp/v2/posts?per_page=100"

EXPECTED_TITLES = [
    "UltraBlend 3000 Product Guide",
    "SafeGrill Pro Manual",
    "Returns & Refunds Policy",
    "Employee Leave Policy",
    "Maintenance & Support",
]


def main():
    print(f"Sending GET request to: {API_URL}")

    try:
        response = requests.get(API_URL, timeout=10)
        print(f"HTTP Status Code: {response.status_code}")
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to WordPress REST API: {e}")
        print("WordPress REST API test: FAIL")
        sys.exit(1)

    try:
        posts = response.json()
    except ValueError as e:
        print(f"Error parsing JSON response: {e}")
        print("WordPress REST API test: FAIL")
        sys.exit(1)

    print(f"Total posts returned: {len(posts)}\n")

    fetched_titles = set()

    print("--- WordPress Posts ---")
    for idx, post in enumerate(posts, start=1):
        post_id = post.get("id")

        # Parse title from API response
        title_obj = post.get("title", {})
        if isinstance(title_obj, dict):
            raw_title = title_obj.get("rendered", "")
        else:
            raw_title = str(title_obj)
        title = html.unescape(raw_title).strip()

        # Read URL from API response link field
        link = post.get("link", "")

        # Parse rendered content from API response
        content_obj = post.get("content", {})
        if isinstance(content_obj, dict):
            content = content_obj.get("rendered", "")
        else:
            content = str(content_obj)

        fetched_titles.add(title)

        print(f"Post #{idx}")
        print(f"  ID: {post_id}")
        print(f"  Title: {title}")
        print(f"  URL: {link}")
        print(f"  Content: {content}")
        print("-" * 40)

    print("\n--- Title Verification ---")
    all_found = True
    for expected in EXPECTED_TITLES:
        if expected in fetched_titles:
            print(f"[PASS] Found: '{expected}'")
        else:
            print(f"[FAIL] Missing: '{expected}'")
            all_found = False

    print("\n" + "=" * 40)
    if all_found and len(posts) > 0:
        print("WordPress REST API test: PASS")
    else:
        print("WordPress REST API test: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    main()
