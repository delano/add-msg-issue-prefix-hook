import re

import pytest

from add_msg_issue_prefix_hook import add_msg_issue_prefix


def test_modify_commit_message_simple():
    issue_number = "TASK-1234"
    content = (
        "\n# Please enter the commit message for your changes."
        "Lines starting\n# with '#' will be ignored, and an empty message aborts the commit.\n"
    )
    expected_result = issue_number + " " + content
    insert_after = re.compile(add_msg_issue_prefix.DEFAULT_INSERT_AFTER)

    result = add_msg_issue_prefix.modify_commit_message(content, issue_number, insert_after)
    assert result == expected_result


def test_modify_commit_message_with_insert_after():
    issue_number = "TASK-1234"
    content = (
        "task:\n# Please enter the commit message for your changes."
        "Lines starting\n# with '#' will be ignored, and an empty message aborts the commit.\n"
    )
    expected_result = (
        "task: TASK-1234 \n# Please enter the commit message for your changes."
        "Lines starting\n# with '#' will be ignored, and an empty message aborts the commit.\n"
    )
    insert_after = re.compile("^task:")

    result = add_msg_issue_prefix.modify_commit_message(content, issue_number, insert_after)
    assert result == expected_result


def test_modify_commit_message_insert_after_not_found():
    issue_number = "TASK-1234"
    content = (
        "\n# Please enter the commit message for your changes."
        "Lines starting\n# with '#' will be ignored, and an empty message aborts the commit.\n"
    )
    expected_result = issue_number + " " + content
    insert_after = re.compile("^task:")

    result = add_msg_issue_prefix.modify_commit_message(content, issue_number, insert_after)
    assert result == expected_result


@pytest.mark.parametrize(
    "pattern, branch_name, expected_ticket_id",
    [
        (r"TASK-\d+", "feature/TASK-1234-add-new-feature", "TASK-1234"),  # simple match
        (r"TASK-\d+", "feature/add-new-feature", None),  # no match
        (r"TASK-\d+", "feature/TASK-1234-and-TASK-5678", "TASK-1234"),  # first match
    ],
)
def test_get_ticket_id_from_branch_name_basic_parametrized(
    pattern, branch_name, expected_ticket_id
):
    """
    Parametrized test for the extraction of a ticket ID from a branch name.

    It tests for the correct handling of basic regex patterns, to ensure the correct match
    (the first one) is returned.
    """
    ticket_id = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=pattern, branch=branch_name
    )
    assert ticket_id == expected_ticket_id, (
        f"Failed for pattern: {pattern}, branch_name: {branch_name}, getting wrong ticket_id: {ticket_id}"
    )


@pytest.mark.parametrize(
    "pattern, exclude_pattern, branch_name, expected_ticket_id",
    [
        (  # exclude automated branches with session IDs
            r"[A-Z]{2,10}-\d+",
            r"^automated/",
            "automated/investigate-cors-csp-issues-011CUqK156JKVDtxNkCKY9uR",
            None,
        ),
        (  # exclude automated branches with session IDs
            r"[A-Z]{2,10}-\d+",
            r"^automated/",
            "automated/dynamic-page-titles-011CUpQfcCC8Mk9XBEVYwHQ2",
            None,
        ),
        (  # exclude pattern doesn't match, extract normally
            r"[A-Z]{2,10}-\d+",
            r"^automated/",
            "feature/PROJ-123-add-feature",
            "PROJ-123",
        ),
        (  # no exclude pattern, extract normally even from automated branch
            r"[A-Z]{2,10}-\d+",
            None,
            "automated/ISSUE-456-bugfix",
            "ISSUE-456",
        ),
        (  # exclude multiple prefixes (e.g., bot-created branches)
            r"[A-Z]{2,10}-\d+",
            r"^(automated|dependabot|renovate)/",
            "renovate/update-dependencies-DEPS-999",
            None,
        ),
        (  # exclude pattern doesn't match multiple prefixes
            r"[A-Z]{2,10}-\d+",
            r"^(automated|dependabot|renovate)/",
            "feature/TASK-789-new-feature",
            "TASK-789",
        ),
    ],
)
def test_get_ticket_id_from_branch_name_with_exclude_pattern(
    pattern, exclude_pattern, branch_name, expected_ticket_id
):
    """
    Test the exclude pattern functionality.

    Verifies that branches matching the exclude pattern return None,
    while other branches are processed normally.
    """
    pattern_compiled = re.compile(pattern)
    exclude_pattern_compiled = re.compile(exclude_pattern) if exclude_pattern else None

    ticket_id = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=pattern_compiled, branch=branch_name, exclude_pattern=exclude_pattern_compiled
    )
    assert ticket_id == expected_ticket_id, (
        f"Failed for pattern: {pattern}, exclude_pattern: {exclude_pattern}, "
        f"branch_name: {branch_name}, expected: {expected_ticket_id}, got: {ticket_id}"
    )


@pytest.mark.parametrize(
    "pattern, branch_name, expected_ticket_id",
    [
        (  # two groups
            r"(TASK-\d+)|(BUG-\d+)",
            "feature/TASK-1234-add-new-feature",
            "TASK-1234",
        ),
        (  # two groups, match the second
            r"(TASK-\d+)|(BUG-\d+)",
            "bugfix/BUG-1234-add-new-feature",
            "BUG-1234",
        ),
        (  # one group and additional part without group
            r"(TASK|BUG|FEATURE)-\d+",
            "feature/FEATURE-1234-add-new-feature",
            "FEATURE-1234",
        ),
        (  # regex with lookahead
            r"(?<=feature/)(TASK|BUG)-\d+",
            "feature/TASK-9999-add-new-feature",
            "TASK-9999",
        ),
        (  # nested groups
            r"((?<=feature/)(TASK|BUG|FEATURE)-\d+)",
            "feature/FEATURE-1234-add-new-feature",
            "FEATURE-1234",
        ),
    ],
)
def test_get_ticket_id_from_branch_name_using_regex_groups_parametrized(
    pattern, branch_name, expected_ticket_id
):
    """
    Parametrized test for the extraction of a ticket ID from a branch name.

    It tests for the correct handling of regex patterns containing one or more groups.
    """

    ticket_id = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=pattern, branch=branch_name
    )
    assert ticket_id == expected_ticket_id, (
        f"Failed for pattern: {pattern}, branch_name: {branch_name}, getting wrong ticket_id: {ticket_id}"
    )


@pytest.mark.parametrize(
    "pattern, exclude_pattern, branch_name, expected_ticket_id",
    [
        (  # exclude automated branches with session IDs
            r"[A-Z]{2,10}-\d+",
            r"^automated/",
            "automated/investigate-cors-csp-issues-011CUqK156JKVDtxNkCKY9uR",
            None,
        ),
        (  # exclude automated branches with session IDs
            r"[A-Z]{2,10}-\d+",
            r"^automated/",
            "automated/dynamic-page-titles-011CUpQfcCC8Mk9XBEVYwHQ2",
            None,
        ),
        (  # exclude pattern doesn't match, extract normally
            r"[A-Z]{2,10}-\d+",
            r"^automated/",
            "feature/PROJ-123-add-feature",
            "PROJ-123",
        ),
        (  # no exclude pattern, extract normally even from automated branch
            r"[A-Z]{2,10}-\d+",
            None,
            "automated/ISSUE-456-bugfix",
            "ISSUE-456",
        ),
        (  # exclude multiple prefixes (e.g., bot-created branches)
            r"[A-Z]{2,10}-\d+",
            r"^(automated|dependabot|renovate)/",
            "renovate/update-dependencies-DEPS-999",
            None,
        ),
        (  # exclude pattern doesn't match multiple prefixes
            r"[A-Z]{2,10}-\d+",
            r"^(automated|dependabot|renovate)/",
            "feature/TASK-789-new-feature",
            "TASK-789",
        ),
    ],
)
def test_get_ticket_id_from_branch_name_with_exclude_pattern(
    pattern, exclude_pattern, branch_name, expected_ticket_id
):
    """
    Test the exclude pattern functionality.

    Verifies that branches matching the exclude pattern return None,
    while other branches are processed normally.
    """
    pattern_compiled = re.compile(pattern)
    exclude_pattern_compiled = re.compile(exclude_pattern) if exclude_pattern else None

    ticket_id = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=pattern_compiled, branch=branch_name, exclude_pattern=exclude_pattern_compiled
    )
    assert ticket_id == expected_ticket_id, (
        f"Failed for pattern: {pattern}, exclude_pattern: {exclude_pattern}, "
        f"branch_name: {branch_name}, expected: {expected_ticket_id}, got: {ticket_id}"
    )


# --- fork additions: named `id` group extraction + separate tag pattern -------

# The onetimesecret branch-extraction pattern (see .pre-commit-config.yaml).
OTS_PATTERN = (
    r"(?:^|(?<=/))(?:issue-(?P<id>[0-9]{1,5})|i18n(?=/)|"
    r"[A-Za-z][A-Za-z0-9]{1,11}-[0-9]{1,5}|[0-9]{2,5})(?![0-9])"
)
# The onetimesecret tag-detection pattern used by has_tag().
OTS_TAG_PATTERN = r"[A-Za-z0-9][A-Za-z0-9._-]*"


@pytest.mark.parametrize(
    "branch_name, expected_ticket_id",
    [
        # real issue references — preserved
        ("feature/3840-sso-linking", "3840"),
        ("fix/regression-3884", "regression-3884"),
        ("issue-1234-do-thing", "1234"),        # `issue-` prefix stripped via `id` group
        ("fix/issue-42-thing", "42"),
        ("i18n/de_AT-drain", "i18n"),
        # version / encoding tokens — must NOT be mistaken for issue IDs
        ("fix/tailwind-v4-button-cursor", None),
        ("fix/utf8-sanitizer", None),
        ("feat/oauth2-pkce", None),
        ("chore/sha256-mig", None),
        ("feat/py311-bump", None),
        ("fix/s3-upload", None),
        ("rel/0.26.2", None),
    ],
)
def test_ots_branch_extraction(branch_name, expected_ticket_id):
    """The onetimesecret pattern extracts real issue IDs and ignores version tokens."""
    ticket_id = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=re.compile(OTS_PATTERN), branch=branch_name
    )
    assert ticket_id == expected_ticket_id, (
        f"branch {branch_name!r}: expected {expected_ticket_id!r}, got {ticket_id!r}"
    )


def test_named_id_group_takes_precedence():
    """A matched `id` group is returned in place of the whole match."""
    result = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=re.compile(r"issue-(?P<id>[0-9]+)"), branch="issue-99-x"
    )
    assert result == "99"


def test_unmatched_id_group_falls_back_to_whole_match():
    """When the `id` group is present but does not participate, group(0) is used."""
    result = add_msg_issue_prefix.get_ticket_id_from_branch_name(
        pattern=re.compile(r"(?:issue-(?P<id>[0-9]+)|(?:BUG-[0-9]+))"),
        branch="feature/BUG-7",
    )
    assert result == "BUG-7"


@pytest.mark.parametrize(
    "subject, expected",
    [
        ("[#3891] Fix hook", True),
        ("[#I18N] Update locales", True),          # regression: was undetected before --tag-pattern
        ("[#REGRESSION-3884] fix thing", True),
        ("[#1234] issue branch", True),
        ("Plain subject with no tag", False),
    ],
)
def test_has_tag_with_ots_tag_pattern(subject, expected):
    """The dedicated tag pattern detects every emitted [#...] tag, incl. [#I18N]."""
    assert add_msg_issue_prefix.has_tag(subject, "[#{}]", OTS_TAG_PATTERN) is expected


def test_i18n_double_prefix_regression():
    """[#I18N] is NOT detected by the branch pattern but IS by the tag pattern."""
    # Branch pattern (with the trailing-slash i18n rule) misses the subject tag...
    assert add_msg_issue_prefix.has_tag("[#I18N] x", "[#{}]", OTS_PATTERN) is False
    # ...which is exactly why a separate tag pattern is required to stop reword
    # from double-prefixing i18n commits.
    assert add_msg_issue_prefix.has_tag("[#I18N] x", "[#{}]", OTS_TAG_PATTERN) is True
