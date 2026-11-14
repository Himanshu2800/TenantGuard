
def normalize_users(graph_users: list) -> dict:
    users = []
    for user in graph_users:
        normalized_user = {
            "id": user.get("id"),
            "user": user.get("userPrincipalName"),
            "display_name": user.get("displayName"),
            "account_enabled": user.get("accountEnabled"),
            "mfa_enabled": None,
            "legacy_auth_enabled": None
        }
        users.append(normalized_user)
    return {
        "users": users,
        "total_users": len(users),
        "source": "microsoft_graph"
    }
