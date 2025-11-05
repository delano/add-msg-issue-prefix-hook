add-msg-issue-prefix-hook
=========================

A prepare-commit-msg hook for.

See also: https://github.com/pre-commit/pre-commit


### Using with pre-commit

Add this to your `.pre-commit-config.yaml`

```yaml
-   repo: https://github.com/avilaton/add-msg-issue-prefix-hook
    rev: v0.0.8  # Use the ref you want to point at
    hooks:
    -   id: add-msg-issue-prefix
```

and install prepare-commit-msg hooks using
```
pre-commit install --hook-type prepare-commit-msg
```

### Optional template argument

Change how the issue is rendered to the commit message using the `--template` argument.

```yaml
-   repo: https://github.com/avilaton/add-msg-issue-prefix-hook
    rev: v0.0.8  # Use the ref you want to point at
    hooks:
    -   id: add-msg-issue-prefix
        args:
            - --template=[{}]

```

### Optional default argument

Change how the issue is rendered to the commit message using the `--default` argument.

```yaml
-   repo: https://github.com/avilaton/add-msg-issue-prefix-hook
    rev: v0.0.8  # Use the ref you want to point at
    hooks:
    -   id: add-msg-issue-prefix
        args: ["--default=[NOJIRA]"]
```

### Optional insert after argument

Customize where the issue key is inserted using regular expressions. The following example allows commit messages of the form `feat: add feature` to be updated to `feat: [ABC-123] add feature`.

```yaml
-   repo: https://github.com/avilaton/add-msg-issue-prefix-hook
    rev: v0.0.8  # Use the ref you want to point at
    hooks:
    -   id: add-msg-issue-prefix
        name: add-msg-issue-prefix-test
        args: ["--insert-after", "^feat.?:|^fix.?:"]
```

### Optional exclude pattern argument

Exclude branches from issue key extraction using the --exclude-pattern argument. This is useful for automated branches that may contain patterns that look like issue numbers but aren't. The following example excludes branches starting with automated/, dependabot/, or renovate/:

```yaml
-   repo: https://github.com/avilaton/add-msg-issue-prefix-hook
    rev: v0.0.8  # Use the ref you want to point at
    hooks:
    -   id: add-msg-issue-prefix
        args:
            - "--exclude-pattern"
            - "^(automated|dependabot|renovate)/"
```

Common use cases:
- Exclude bot-created branches: `--exclude-pattern "^(dependabot|renovate)/"`
- Exclude automated tool branches: `--exclude-pattern "^automated/"`
- Exclude temporary branches: `--exclude-pattern "^(tmp|temp)/"`

## Development

To run tests:
```bash
poetry run python -m pytest .
```
