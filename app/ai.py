from app.models import Asset


def build_query_prompt(question: str, assets: list[Asset]) -> str:
    assets_summary = "\n".join(
        [f"- {asset.type}: {asset.value} (status={asset.status}, tags={asset.tags}, source={asset.source})" for asset in assets]
    )
    return (
        "Asset query prompt:\n"
        "Assets:\n" + assets_summary + "\n\n"
        "Question:\n" + question
    )


def build_report_prompt(question: str, assets: list[Asset]) -> str:
    asset_lines = "\n".join(
        [f"- {asset.type} {asset.id} {asset.value} status={asset.status} tags={asset.tags} metadata={asset.metadata_}" for asset in assets]
    )
    return (
        "Asset report prompt:\n"
        "Assets:\n" + asset_lines + "\n\n"
        "Question:\n" + question
    )


def extract_ids_from_answer(answer: str) -> list[str]:
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    ids: list[str] = []
    for line in lines:
        if line.startswith("MatchedAssetIDs:"):
            ids_text = line.split(":", 1)[1].strip()
            ids = [item.strip() for item in ids_text.split(",") if item.strip()]
            break
    return ids


def answer_question(question: str, assets: list[Asset]) -> tuple[str, list[str]]:
    normalized = question.strip().lower()
    matches = []
    for asset in assets:
        metadata_values = asset.metadata_ if asset.metadata_ is not None else {}
        extra_text = " ".join(str(v) for v in metadata_values.values())
        data = f"{asset.type} {asset.value} {' '.join(asset.tags)} {extra_text}".lower()
        if any(token in data for token in normalized.split()):
            matches.append(asset.id)

    if matches:
        answer = f"Found {len(matches)} matching assets. MatchedAssetIDs: {', '.join(matches)}"
    else:
        answer = "No matching assets found. MatchedAssetIDs:"
    return answer, matches


def create_report(question: str, assets: list[Asset]) -> str:
    summary_lines = [
        f"- {asset.type} {asset.value} status={asset.status} tags={asset.tags}" for asset in assets[:20]
    ]
    report = "Report:\n" + "\n".join(summary_lines)
    report += f"\n\nQuestion: {question}"
    return report
