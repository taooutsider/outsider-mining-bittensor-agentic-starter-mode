"""Bounded, read-only static audits for public GitHub repositories."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
from tempfile import TemporaryDirectory
from typing import Any, BinaryIO, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

from .assessment import evaluate_profile


USER_AGENT = "outsider-mining-bts-miner/1.1"
DEFAULT_LIMITS = {
    "max_download_bytes": 25 * 1024 * 1024,
    "max_archive_members": 10_000,
    "max_archive_files": 5_000,
    "max_uncompressed_bytes": 100 * 1024 * 1024,
    "max_analyzed_files": 1_200,
    "max_file_bytes": 512 * 1024,
}

_OWNER_REPO = re.compile(r"^[A-Za-z0-9_.-]+$")
_SHA = re.compile(r"^[0-9a-f]{40}$")
_TEXT_SUFFIXES = {
    ".cfg",
    ".conf",
    ".go",
    ".ini",
    ".js",
    ".json",
    ".md",
    ".py",
    ".rs",
    ".sh",
    ".toml",
    ".ts",
    ".txt",
    ".yaml",
    ".yml",
}
_TEXT_NAMES = {
    ".env.example",
    ".gitignore",
    "cargo.lock",
    "dockerfile",
    "gemfile",
    "makefile",
    "package-lock.json",
    "pipfile",
    "procfile",
    "requirements.txt",
}
_MANIFEST_NAMES = {
    "cargo.toml",
    "docker-compose.yaml",
    "docker-compose.yml",
    "package.json",
    "pipfile",
    "pyproject.toml",
    "requirements.txt",
    "setup.cfg",
    "setup.py",
}
_SECRET_REDACTIONS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bfc-[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bcpk_[A-Za-z0-9._-]{16,}\b"),
    re.compile(r"\bgh[opurs]_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\b5[1-9A-HJ-NP-Za-km-z]{46,48}\b"),
)
_ENV_NAME = re.compile(
    r"\b[A-Z][A-Z0-9_]{2,80}(?:API_KEY|ACCESS_TOKEN|AUTH_TOKEN|SECRET_KEY)\b"
)
_PORT_PATTERNS = (
    re.compile(r"\bEXPOSE\s+([0-9]{2,5})\b", re.IGNORECASE),
    re.compile(r"--(?:axon[._-])?port(?:=|\s+)([0-9]{2,5})\b", re.IGNORECASE),
    re.compile(r"\b(?:listen_)?port\s*[:=]\s*[\"']?([0-9]{2,5})\b", re.IGNORECASE),
    re.compile(r"[\"']([0-9]{2,5}):[0-9]{2,5}[\"']"),
)

_PROVIDER_PATTERNS = {
    "anthropic": re.compile(r"\banthropic\b", re.IGNORECASE),
    "basilica": re.compile(r"\bbasilica\b", re.IGNORECASE),
    "chutes": re.compile(r"\bchutes\b", re.IGNORECASE),
    "firecrawl": re.compile(r"\bfirecrawl\b", re.IGNORECASE),
    "google_search": re.compile(r"\bgoogle (?:custom )?search\b|\bGSE_CX\b", re.IGNORECASE),
    "hugging_face": re.compile(r"\bhugging\s*face\b|\bHF_TOKEN\b", re.IGNORECASE),
    "openai": re.compile(r"\bopenai\b", re.IGNORECASE),
    "openrouter": re.compile(r"\bopenrouter\b", re.IGNORECASE),
    "scrapingdog": re.compile(r"\bscrapingdog\b", re.IGNORECASE),
    "serper": re.compile(r"\bserper\b", re.IGNORECASE),
    "the_graph": re.compile(
        r"\bTHEGRAPH_API_KEY\b|\bGRAPH_API_KEY\b|"
        r"(?:api|gateway)\.thegraph\.com|\bthegraph\.com\b",
        re.IGNORECASE,
    ),
    "wandb": re.compile(r"\bwandb\b|\bWEIGHTS_AND_BIASES\b", re.IGNORECASE),
}
_GPU_STRONG_PATTERNS = {
    "cuda_runtime": re.compile(
        r"torch\.cuda|cuda\.is_available|nvidia-smi|runtime\s*:\s*nvidia|--gpus\b",
        re.IGNORECASE,
    ),
    "gpu_requirement": re.compile(
        r"(?:requires?|minimum|recommended).{0,40}\bGPU\b|"
        r"\bGPU\b.{0,40}(?:required|minimum)|\bVRAM\b",
        re.IGNORECASE,
    ),
    "gpu_serving_stack": re.compile(
        r"\bvllm\b|\bbitsandbytes\b|\bflash[-_]attn\b|\bxformers\b|nvidia-cuda",
        re.IGNORECASE,
    ),
}
_GPU_WEAK = re.compile(
    r"\btorch\b|\btransformers\b|\baccelerate\b|\bGPU\b", re.IGNORECASE
)
_SCORING_PATTERNS = {
    "reward_function": re.compile(
        r"\bdef\s+(?:get_)?reward\b|\breward[_ ](?:function|model)\b", re.IGNORECASE
    ),
    "score_function": re.compile(
        r"\bdef\s+(?:compute_?|calculate_?)?score\b|\bscoring[_ ](?:function|logic)\b",
        re.IGNORECASE,
    ),
    "weight_setting": re.compile(
        r"\bset_weights\b|\bnormalized?_weights?\b|\bweight[_ ]setting\b",
        re.IGNORECASE,
    ),
    "validator_forward": re.compile(
        r"\bclass\s+\w*validator\b|\bvalidator[_ ]forward\b", re.IGNORECASE
    ),
}
_UPTIME_PATTERNS = {
    "axon_service": re.compile(r"\baxon\.(?:serve|start)\b|\bserve_axon\b", re.IGNORECASE),
    "daemon_manager": re.compile(r"\bpm2\b|\bsystemd\b|\bsupervisor(?:d)?\b", re.IGNORECASE),
    "continuous_loop": re.compile(
        r"\bserve_forever\b|\bwhile\s+true\b|\brestart\s*:\s*(?:always|unless-stopped)",
        re.IGNORECASE,
    ),
    "continuous_uptime": re.compile(r"\b24\s*/\s*7\b|\bcontinuous uptime\b", re.IGNORECASE),
}
_ELIGIBILITY_PATTERNS = {
    "account_age": re.compile(r"\baccount[_ -]?age\b|\b[0-9]{2,3}\s+days?\b", re.IGNORECASE),
    "challenge_window": re.compile(
        r"\bchallenge[_ -]?(?:window|deadline|close)\b|\bsubmission window\b",
        re.IGNORECASE,
    ),
    "collateral": re.compile(r"\bcollateral\b|\bsecurity deposit\b", re.IGNORECASE),
    "github_contribution": re.compile(
        r"\bpull request\b|\bmerged PR\b|\bgithub account\b", re.IGNORECASE
    ),
    "kyc": re.compile(r"\bKYC\b|\bidentity verification\b", re.IGNORECASE),
    "minimum_stake": re.compile(
        r"\bmin(?:imum)?[_ -]?stake\b|\bstake requirement\b", re.IGNORECASE
    ),
    "registration": re.compile(
        r"\bregister(?:ed|ing|ation)?\b.{0,30}\b(?:hotkey|subnet|netuid)\b",
        re.IGNORECASE,
    ),
    "whitelist": re.compile(r"\bwhite[-_ ]?list(?:ed|ing)?\b", re.IGNORECASE),
}


class RepositoryAuditError(ValueError):
    """Safe, user-facing repository audit failure."""


@dataclass(frozen=True)
class GitHubRepository:
    owner: str
    name: str
    canonical_url: str


@dataclass(frozen=True)
class SourceFile:
    path: str
    text: str
    size_bytes: int


def parse_github_url(value: str) -> GitHubRepository:
    """Accept only canonical-style public GitHub repository HTTPS URLs."""

    parsed = urlparse(value.strip())
    try:
        parsed_port = parsed.port
    except ValueError as exc:
        raise RepositoryAuditError("The GitHub URL contains an invalid port.") from exc
    if (
        parsed.scheme != "https"
        or parsed.hostname not in {"github.com", "www.github.com"}
        or parsed.username
        or parsed.password
        or parsed_port
        or parsed.query
        or parsed.fragment
    ):
        raise RepositoryAuditError(
            "Use a public HTTPS GitHub URL in the form https://github.com/owner/repo."
        )

    parts = [part for part in parsed.path.split("/") if part]
    if len(parts) != 2:
        raise RepositoryAuditError(
            "The GitHub URL must identify exactly one owner and repository."
        )
    owner, name = parts
    if name.endswith(".git"):
        name = name[:-4]
    if (
        not owner
        or not name
        or not _OWNER_REPO.fullmatch(owner)
        or not _OWNER_REPO.fullmatch(name)
        or owner in {".", ".."}
        or name in {".", ".."}
    ):
        raise RepositoryAuditError("The GitHub owner or repository name is invalid.")
    return GitHubRepository(owner, name, f"https://github.com/{owner}/{name}")


def _sanitize_text(value: Any, limit: int = 280) -> str:
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(value or "")).strip()
    for pattern in _SECRET_REDACTIONS:
        text = pattern.sub("[REDACTED]", text)
    return text[:limit]


def _request_json(url: str, timeout_seconds: int) -> dict[str, Any]:
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            if urlparse(response.geturl()).hostname != "api.github.com":
                raise RepositoryAuditError(
                    "GitHub metadata redirected to an unsafe host."
                )
            payload = response.read(1_048_577)
    except RepositoryAuditError:
        raise
    except HTTPError as exc:
        if exc.code == 404:
            raise RepositoryAuditError(
                "The public GitHub repository or commit was not found."
            ) from exc
        if exc.code in {403, 429}:
            raise RepositoryAuditError(
                "GitHub denied the unauthenticated request or its rate limit was reached."
            ) from exc
        raise RepositoryAuditError(f"GitHub returned HTTP {exc.code}.") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RepositoryAuditError("GitHub could not be reached safely.") from exc
    if len(payload) > 1_048_576:
        raise RepositoryAuditError("GitHub metadata exceeded the safe response limit.")
    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RepositoryAuditError("GitHub returned invalid metadata.") from exc
    if not isinstance(data, dict):
        raise RepositoryAuditError("GitHub returned an unexpected metadata shape.")
    return data


def _fetch_metadata(
    requested: GitHubRepository, timeout_seconds: int
) -> dict[str, Any]:
    api_base = (
        "https://api.github.com/repos/"
        f"{quote(requested.owner, safe='')}/{quote(requested.name, safe='')}"
    )
    repo = _request_json(api_base, timeout_seconds)
    if repo.get("private") is True:
        raise RepositoryAuditError("Private repositories are outside repo-audit scope.")

    full_name = repo.get("full_name")
    default_branch = repo.get("default_branch")
    html_url = repo.get("html_url")
    if (
        not isinstance(full_name, str)
        or "/" not in full_name
        or not isinstance(default_branch, str)
        or not default_branch
        or not isinstance(html_url, str)
    ):
        raise RepositoryAuditError("GitHub repository metadata is incomplete.")

    canonical_owner, canonical_name = full_name.split("/", 1)
    canonical = parse_github_url(
        f"https://github.com/{canonical_owner}/{canonical_name}"
    )
    commit = _request_json(
        f"https://api.github.com/repos/{quote(canonical.owner, safe='')}/"
        f"{quote(canonical.name, safe='')}/commits/{quote(default_branch, safe='')}",
        timeout_seconds,
    )
    sha = commit.get("sha")
    if not isinstance(sha, str) or not _SHA.fullmatch(sha):
        raise RepositoryAuditError("GitHub did not return a valid commit SHA.")

    license_data = repo.get("license")
    license_id = (
        license_data.get("spdx_id")
        if isinstance(license_data, dict)
        and isinstance(license_data.get("spdx_id"), str)
        else None
    )
    size_kb = repo.get("size")
    if isinstance(size_kb, bool) or not isinstance(size_kb, int) or size_kb < 0:
        size_kb = None

    return {
        "requested_url": requested.canonical_url,
        "canonical_url": canonical.canonical_url,
        "owner": canonical.owner,
        "name": canonical.name,
        "full_name": f"{canonical.owner}/{canonical.name}",
        "default_branch": default_branch,
        "commit_sha": sha,
        "archived": repo.get("archived") is True,
        "fork": repo.get("fork") is True,
        "size_kb": size_kb,
        "license": license_id,
        "description": _sanitize_text(repo.get("description")),
        "pushed_at": _sanitize_text(repo.get("pushed_at"), 40) or None,
        "updated_at": _sanitize_text(repo.get("updated_at"), 40) or None,
        "redirected": canonical.canonical_url.lower()
        != requested.canonical_url.lower(),
    }


def _download_archive(
    metadata: dict[str, Any],
    destination: Path,
    max_bytes: int,
    timeout_seconds: int,
) -> int:
    url = (
        "https://codeload.github.com/"
        f"{quote(metadata['owner'], safe='')}/{quote(metadata['name'], safe='')}/"
        f"tar.gz/{metadata['commit_sha']}"
    )
    request = Request(url, headers={"User-Agent": USER_AGENT})
    total = 0
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            final_host = urlparse(response.geturl()).hostname
            if final_host != "codeload.github.com":
                raise RepositoryAuditError("GitHub archive redirected to an unsafe host.")
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > max_bytes:
                raise RepositoryAuditError(
                    "Repository archive exceeds the configured download limit."
                )
            with destination.open("wb") as handle:
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > max_bytes:
                        raise RepositoryAuditError(
                            "Repository archive exceeded the configured download limit."
                        )
                    handle.write(chunk)
    except RepositoryAuditError:
        raise
    except HTTPError as exc:
        raise RepositoryAuditError(
            f"GitHub archive download returned HTTP {exc.code}."
        ) from exc
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise RepositoryAuditError("GitHub archive download failed safely.") from exc
    return total


def _safe_member_path(name: str) -> str:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise RepositoryAuditError("Repository archive contains an unsafe path.")
    parts = path.parts[1:] if len(path.parts) > 1 else path.parts
    relative = PurePosixPath(*parts)
    if not relative.parts or str(relative) in {"", "."}:
        return ""
    sanitized = _sanitize_text(str(relative), 300).replace("`", "_")
    return re.sub(r"[^A-Za-z0-9._/ @()+,=\-]", "_", sanitized)


def _is_text_candidate(path: str) -> bool:
    pure = PurePosixPath(path)
    name = pure.name.lower()
    if (
        name.startswith("readme")
        or name == ".env"
        or name.startswith(".env.")
        or name in _TEXT_NAMES
        or name in _MANIFEST_NAMES
    ):
        return True
    return pure.suffix.lower() in _TEXT_SUFFIXES


def _analysis_priority(path: str) -> tuple[int, str]:
    lowered = path.lower()
    name = PurePosixPath(path).name.lower()
    if name.startswith("readme"):
        return (0, lowered)
    if any(token in lowered for token in ("miner", "validator", "reward", "scor", "weight")):
        return (1, lowered)
    if name in _MANIFEST_NAMES or "docker" in name or "compose" in name:
        return (2, lowered)
    if lowered.startswith("docs/") or "/docs/" in lowered:
        return (3, lowered)
    return (4, lowered)


def _read_source_files(
    archive_path: Path, limits: dict[str, int]
) -> tuple[list[SourceFile], dict[str, Any], list[str]]:
    warnings: list[str] = []
    members: list[tuple[str, tarfile.TarInfo]] = []
    total_members = 0
    total_files = 0
    uncompressed_bytes = 0

    try:
        archive = tarfile.open(archive_path, mode="r:gz")
    except (tarfile.TarError, OSError) as exc:
        raise RepositoryAuditError("GitHub returned an invalid repository archive.") from exc

    with archive:
        for member in archive:
            total_members += 1
            if total_members > limits["max_archive_members"]:
                raise RepositoryAuditError(
                    "Repository exceeds the configured archive member limit."
                )
            if not member.isfile():
                continue
            total_files += 1
            if total_files > limits["max_archive_files"]:
                raise RepositoryAuditError(
                    "Repository exceeds the configured archive file limit."
                )
            if member.size < 0:
                raise RepositoryAuditError("Repository archive contains an invalid file.")
            uncompressed_bytes += member.size
            if uncompressed_bytes > limits["max_uncompressed_bytes"]:
                raise RepositoryAuditError(
                    "Repository exceeds the configured uncompressed size limit."
                )
            relative = _safe_member_path(member.name)
            if relative and _is_text_candidate(relative):
                members.append((relative, member))

        members.sort(key=lambda item: _analysis_priority(item[0]))
        source_files: list[SourceFile] = []
        skipped_large = 0
        skipped_binary = 0
        for path, member in members:
            if len(source_files) >= limits["max_analyzed_files"]:
                break
            if member.size > limits["max_file_bytes"]:
                skipped_large += 1
                continue
            stream: BinaryIO | None = archive.extractfile(member)
            if stream is None:
                continue
            payload = stream.read(limits["max_file_bytes"] + 1)
            if len(payload) > limits["max_file_bytes"]:
                skipped_large += 1
                continue
            if b"\x00" in payload:
                skipped_binary += 1
                continue
            source_files.append(
                SourceFile(path, payload.decode("utf-8", errors="replace"), member.size)
            )

    if len(members) > len(source_files):
        warnings.append("Not every text candidate was analyzed because bounded limits apply.")
    if skipped_large:
        warnings.append(f"{skipped_large} oversized text candidate(s) were skipped.")
    if skipped_binary:
        warnings.append(f"{skipped_binary} binary candidate(s) were skipped.")
    return (
        source_files,
        {
            "archive_members": total_members,
            "archive_files": total_files,
            "archive_uncompressed_bytes": uncompressed_bytes,
            "text_candidates": len(members),
            "text_files_analyzed": len(source_files),
        },
        warnings,
    )


def _matching_files(
    files: list[SourceFile], pattern: re.Pattern[str], limit: int = 40
) -> list[str]:
    return sorted({item.path for item in files if pattern.search(item.text)})[:limit]


def _path_candidates(files: list[SourceFile], tokens: tuple[str, ...]) -> list[str]:
    matches = {
        item.path
        for item in files
        if any(token in item.path.lower() for token in tokens)
    }
    return sorted(matches)[:60]


def _miner_entrypoint_candidates(files: list[SourceFile]) -> list[str]:
    matches: set[str] = set()
    for item in files:
        lowered = item.path.lower()
        pure = PurePosixPath(lowered)
        if "miner" not in lowered or lowered.startswith("tests/") or "/tests/" in lowered:
            continue
        if (
            pure.suffix in {".py", ".sh", ".js", ".ts"}
            or pure.name.startswith("readme")
            or "docker-compose.miner" in pure.name
        ):
            matches.add(item.path)
    return sorted(matches)[:60]


def _detect_ports(files: list[SourceFile]) -> list[int]:
    ports: set[int] = set()
    for item in files:
        for pattern in _PORT_PATTERNS:
            for match in pattern.finditer(item.text):
                value = int(match.group(1))
                if value in {80, 443} or 1_024 <= value <= 65_535:
                    ports.add(value)
                    if len(ports) >= 32:
                        return sorted(ports)
    return sorted(ports)


def _detect_named_signals(
    files: list[SourceFile], patterns: dict[str, re.Pattern[str]]
) -> tuple[list[str], list[str]]:
    signals: set[str] = set()
    paths: set[str] = set()
    for item in files:
        for name, pattern in patterns.items():
            if pattern.search(item.text):
                signals.add(name)
                paths.add(item.path)
    return sorted(signals), sorted(paths)[:60]


def _detect_gpu(files: list[SourceFile]) -> tuple[str, list[str], list[str]]:
    signals: set[str] = set()
    strong_paths: set[str] = set()
    weak_paths: set[str] = set()
    for item in files:
        lowered_path = item.path.lower()
        for name, pattern in _GPU_STRONG_PATTERNS.items():
            if not pattern.search(item.text):
                continue
            if name == "gpu_requirement":
                requirement_context = (
                    PurePosixPath(lowered_path).name.startswith("readme")
                    or lowered_path.startswith("docs/")
                    or "/docs/" in lowered_path
                    or "docker" in lowered_path
                    or PurePosixPath(lowered_path).name in _MANIFEST_NAMES
                )
                conditional_template = re.search(
                    r"\bif\s+(?:a\s+)?gpu\s+is\s+required\b",
                    item.text,
                    re.IGNORECASE,
                )
                if not requirement_context or conditional_template:
                    continue
            signals.add(name)
            strong_paths.add(item.path)
        if _GPU_WEAK.search(item.text):
            weak_paths.add(item.path)

    if signals:
        classification = "required_signals_detected"
    elif weak_paths:
        classification = "possible_gpu_or_ml_stack"
    else:
        classification = "not_detected_not_proven_absent"
    return classification, sorted(signals), sorted(strong_paths | weak_paths)[:60]


def _analyze_files(files: list[SourceFile]) -> dict[str, Any]:
    readmes = sorted(
        item.path for item in files if PurePosixPath(item.path).name.lower().startswith("readme")
    )[:40]
    manifests = sorted(
        item.path
        for item in files
        if PurePosixPath(item.path).name.lower() in _MANIFEST_NAMES
    )[:60]
    docker_files = sorted(
        item.path
        for item in files
        if "dockerfile" in PurePosixPath(item.path).name.lower()
        or "compose" in PurePosixPath(item.path).name.lower()
    )[:40]
    miner_files = _miner_entrypoint_candidates(files)
    scoring_files = _path_candidates(
        files, ("validator", "reward", "scor", "weight", "incentive")
    )

    scoring_signals, scoring_signal_files = _detect_named_signals(
        files, _SCORING_PATTERNS
    )
    uptime_signals, uptime_files = _detect_named_signals(files, _UPTIME_PATTERNS)
    eligibility_signals, eligibility_files = _detect_named_signals(
        files, _ELIGIBILITY_PATTERNS
    )
    gpu_classification, gpu_strong, gpu_files = _detect_gpu(files)

    api_variables = sorted(
        {
            match.group(0)
            for item in files
            for match in _ENV_NAME.finditer(item.text)
        }
    )[:80]
    providers, provider_files = _detect_named_signals(files, _PROVIDER_PATTERNS)
    api_files = sorted(
        set(provider_files)
        | {
            item.path
            for item in files
            if any(variable in item.text for variable in api_variables)
        }
    )[:60]

    direct_git_dependency_files = _matching_files(
        files, re.compile(r"git\+https://|github\.com/.+@", re.IGNORECASE)
    )
    install_script_files = sorted(
        {
            item.path
            for item in files
            if (
                PurePosixPath(item.path).name.lower()
                in {"install.sh", "setup.sh", "bootstrap.sh"}
                or (
                    PurePosixPath(item.path).suffix.lower()
                    in {".sh", ".md", ".yml", ".yaml"}
                    and re.search(
                        r"(?:curl|wget).{0,120}\|\s*(?:bash|sh)\b|\bsudo\s+",
                        item.text,
                        re.IGNORECASE,
                    )
                )
            )
        }
    )[:40]
    potential_secret_files = sorted(
        {
            item.path
            for item in files
            if re.search(
                r"(?:^|/)\.env$|credential|private[_-]?key|secret",
                item.path,
                re.IGNORECASE,
            )
        }
    )[:40]

    return {
        "readme_files": readmes,
        "miner_entrypoint_candidates": miner_files,
        "validator_scoring_candidates": scoring_files,
        "scoring": {
            "signals": scoring_signals,
            "files": scoring_signal_files,
            "verified": False,
            "note": "Signals are heuristic; validator logic still requires review.",
        },
        "gpu": {
            "classification": gpu_classification,
            "signals": gpu_strong,
            "files": gpu_files,
            "absence_is_proof": False,
        },
        "apis": {
            "environment_variables": api_variables,
            "providers": providers,
            "files": api_files,
            "values_collected": False,
        },
        "ports": _detect_ports(files),
        "uptime": {
            "classification": (
                "continuous_service_signals_detected"
                if uptime_signals
                else "not_detected_not_proven_absent"
            ),
            "signals": uptime_signals,
            "files": uptime_files,
        },
        "eligibility": {
            "signals": eligibility_signals,
            "files": eligibility_files,
            "verified": False,
        },
        "dependencies": {
            "manifest_files": manifests,
            "docker_files": docker_files,
            "direct_git_dependency_files": direct_git_dependency_files,
            "install_script_files": install_script_files,
        },
        "security": {
            "potential_secret_files": potential_secret_files,
            "source_lines_returned": False,
            "repository_code_executed": False,
        },
    }


def build_assessment_profile(
    metadata: dict[str, Any], findings: dict[str, Any], netuid: int | None
) -> dict[str, Any]:
    """Build a conservative profile patch and run it through assess."""

    gpu_classification = findings["gpu"]["classification"]

    return {
        "schema_version": 1,
        "candidate": {
            "netuid": netuid,
            "name": metadata["full_name"],
            "official_repository": metadata["canonical_url"],
            "official_repository_verified": False,
            "evidence_fresh": True,
            "example_only": False,
        },
        "chain": {
            "emission_active": None,
            "miner_allocation_active": None,
            "active_validators": None,
            "active_miners": None,
            "positive_incentive_miners": None,
            "registration_open": None,
            "registration_burn_tao": None,
        },
        "mechanism": {
            "validator_code_reviewed": False,
            "scoring_path_verified": False,
            "dedicated_gpu_required": (
                True if gpu_classification == "required_signals_detected" else None
            ),
            "public_endpoint_required": None,
            "continuous_uptime_required": None,
            "paid_api_required": None,
            "temporary_blockers": (
                ["The repository is archived."] if metadata["archived"] else []
            ),
            "structural_blockers": [],
        },
        "simulation": {
            "available": None,
            "passed": False,
            "method": None,
        },
        "economics": {
            "tao_price_usd": None,
            "daily_reward_tao": {"p10": None, "p50": None, "p90": None},
            "daily_api_cost_usd": None,
            "daily_infra_cost_usd": None,
            "daily_compute_cost_usd": None,
            "amortization_days": 30,
        },
        "operator": {
            "dedicated_gpu_available": None,
            "public_endpoint_available": None,
            "continuous_uptime_available": None,
            "max_daily_api_cost_usd": None,
            "max_daily_infra_cost_usd": None,
            "max_registration_burn_tao": None,
            "max_break_even_days": None,
        },
        "security": {
            "coldkey_on_miner_host": False,
            "human_approval_required": True,
            "secrets_in_profile": False,
        },
    }


def _validate_limits(overrides: dict[str, int] | None) -> dict[str, int]:
    limits = dict(DEFAULT_LIMITS)
    if overrides:
        unknown = sorted(set(overrides) - set(limits))
        if unknown:
            raise RepositoryAuditError(f"Unknown audit limit: {unknown[0]}.")
        for name, value in overrides.items():
            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
                or value > DEFAULT_LIMITS[name]
            ):
                raise RepositoryAuditError(
                    f"{name} must be a positive integer no greater than "
                    f"{DEFAULT_LIMITS[name]}."
                )
        limits.update(overrides)
    for name, value in limits.items():
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise RepositoryAuditError(f"{name} must be a positive integer.")
    return limits


def audit_github_repository(
    url: str,
    *,
    netuid: int | None = None,
    limits: dict[str, int] | None = None,
    timeout_seconds: int = 30,
    metadata_fetcher: Callable[
        [GitHubRepository, int], dict[str, Any]
    ] = _fetch_metadata,
    archive_downloader: Callable[
        [dict[str, Any], Path, int, int], int
    ] = _download_archive,
) -> dict[str, Any]:
    """Fetch and statically inspect one public GitHub repository."""

    if netuid is not None and (
        isinstance(netuid, bool) or not isinstance(netuid, int) or netuid <= 0
    ):
        raise RepositoryAuditError("netuid must be a positive integer.")
    if timeout_seconds <= 0 or timeout_seconds > 120:
        raise RepositoryAuditError("timeout_seconds must be between 1 and 120.")

    requested = parse_github_url(url)
    safe_limits = _validate_limits(limits)
    metadata = metadata_fetcher(requested, timeout_seconds)
    with TemporaryDirectory(prefix="bts-miner-repo-audit-") as temporary:
        archive_path = Path(temporary) / "repository.tar.gz"
        download_bytes = archive_downloader(
            metadata,
            archive_path,
            safe_limits["max_download_bytes"],
            timeout_seconds,
        )
        source_files, inventory, warnings = _read_source_files(
            archive_path, safe_limits
        )

    findings = _analyze_files(source_files)
    profile = build_assessment_profile(metadata, findings, netuid)
    assessment = evaluate_profile(profile)
    audited_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    if metadata["redirected"]:
        warnings.append("The requested GitHub repository redirected to a new canonical URL.")
    if metadata["archived"]:
        warnings.append("The GitHub repository is archived.")
    if findings["gpu"]["classification"] == "not_detected_not_proven_absent":
        warnings.append("No strong GPU signal was detected; absence is not proof.")
    elif findings["gpu"]["classification"] == "possible_gpu_or_ml_stack":
        warnings.append(
            "GPU or ML references were detected, but a miner GPU requirement was not proven."
        )

    return {
        "schema_version": 1,
        "audit_status": "STATIC_AUDIT_COMPLETE",
        "audited_at_utc": audited_at,
        "repository": metadata,
        "limits": {
            **safe_limits,
            "download_bytes": download_bytes,
        },
        "inventory": inventory,
        "findings": findings,
        "warnings": sorted(set(warnings)),
        "assessment_profile": profile,
        "assessment": assessment,
        "approval_gate": {
            "read_only_audit_completed": True,
            "approval_required": True,
            "proposed_next_action": (
                "Verify official subnet linkage and fresh chain state, then request "
                "approval for a bounded local demo."
            ),
            "allowed_without_approval": [
                "refresh_public_metadata",
                "repeat_static_audit",
                "complete_read_only_chain_evidence",
            ],
            "blocked_without_approval": [
                "execute_repository_code",
                "install_repository_dependencies",
                "use_github_credentials",
                "create_fork_issue_or_pull_request",
                "register_hotkey",
                "use_wallet_or_spend_tao",
            ],
        },
    }
