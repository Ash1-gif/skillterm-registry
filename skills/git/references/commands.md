# Git Command Catalogue (git 2.43)

Complete list of commands from `man git`, grouped as Git groups them. Use
`git help <command>` (or `git <command> --help`) for the full man page and
`git <command> -h` for a short usage summary.

## Main Porcelain Commands

| Command | Purpose |
|---------|---------|
| `git add` | Add file contents to the index |
| `git am` | Apply a series of patches from a mailbox |
| `git archive` | Create an archive of files from a named tree |
| `git bisect` | Binary search for the commit that introduced a bug |
| `git branch` | List, create, or delete branches |
| `git bundle` | Move objects and refs by archive |
| `git checkout` | Switch branches or restore working tree files |
| `git cherry-pick` | Apply the changes introduced by existing commits |
| `git citool` | Graphical alternative to git-commit |
| `git clean` | Remove untracked files from the working tree |
| `git clone` | Clone a repository into a new directory |
| `git commit` | Record changes to the repository |
| `git describe` | Human readable name for an object based on an available ref |
| `git diff` | Show changes between commits, commit and working tree, etc. |
| `git fetch` | Download objects and refs from another repository |
| `git format-patch` | Prepare patches for e-mail submission |
| `git gc` | Clean up unnecessary files and optimize the local repository |
| `git grep` | Print lines matching a pattern |
| `git gui` | Portable graphical interface to Git |
| `git init` | Create an empty repository or reinitialize an existing one |
| `git log` | Show commit logs |
| `git maintenance` | Run tasks to optimize repository data |
| `git merge` | Join two or more development histories together |
| `git mv` | Move or rename a file, directory, or symlink |
| `git notes` | Add or inspect object notes |
| `git pull` | Fetch from and integrate with another repository or local branch |
| `git push` | Update remote refs along with associated objects |
| `git range-diff` | Compare two commit ranges (e.g. two versions of a branch) |
| `git rebase` | Reapply commits on top of another base tip |
| `git reset` | Reset current HEAD to the specified state |
| `git restore` | Restore working tree files |
| `git revert` | Revert some existing commits |
| `git rm` | Remove files from the working tree and the index |
| `git shortlog` | Summarize git log output |
| `git show` | Show various types of objects |
| `git sparse-checkout` | Reduce the working tree to a subset of tracked files |
| `git stash` | Stash the changes in a dirty working directory away |
| `git status` | Show the working tree status |
| `git submodule` | Initialize, update or inspect submodules |
| `git switch` | Switch branches |
| `git tag` | Create, list, delete or verify a tag object signed with GPG |
| `git worktree` | Manage multiple working trees |
| `gitk` | The Git repository browser (GUI) |
| `scalar` | Tool for managing large Git repositories |

## Ancillary Commands

### Manipulators

| Command | Purpose |
|---------|---------|
| `git config` | Get and set repository or global options |
| `git fast-export` | Git data exporter |
| `git fast-import` | Backend for fast Git data importers |
| `git filter-branch` | Rewrite branches (destructive; work on a backup clone) |
| `git mergetool` | Run merge conflict resolution tools (interactive) |
| `git pack-refs` | Pack heads and tags for efficient access |
| `git prune` | Prune all unreachable objects from the object database |
| `git reflog` | Manage reflog information |
| `git remote` | Manage set of tracked repositories |
| `git repack` | Pack unpacked objects |
| `git replace` | Create, list, delete refs to replace objects |

### Interrogators

| Command | Purpose |
|---------|---------|
| `git annotate` | Annotate file lines with commit information |
| `git blame` | Show what revision and author last modified each line |
| `git bugreport` | Collect information for a bug report |
| `git count-objects` | Count unpacked objects and their disk consumption |
| `git diagnose` | Generate a zip archive of diagnostic information |
| `git difftool` | Show changes using common diff tools |
| `git fsck` | Verify connectivity and validity of objects |
| `git help` | Display help information |
| `git instaweb` | Browse the working repository in gitweb |
| `git merge-tree` | Perform merge without touching index or working tree |
| `git rerere` | Reuse recorded resolution of conflicted merges |
| `git show-branch` | Show branches and their commits |
| `git verify-commit` | Check GPG signature of commits |
| `git verify-tag` | Check GPG signature of tags |
| `git version` | Display version information |
| `git whatchanged` | Show logs with differences each commit introduces |
| `gitweb` | Git web interface |

### Interacting with Others

| Command | Purpose |
|---------|---------|
| `git archimport` | Import a GNU Arch repository |
| `git cvsexportcommit` | Export a single commit to a CVS checkout |
| `git cvsimport` | Import from CVS |
| `git cvsserver` | CVS server emulator |
| `git imap-send` | Send patches from stdin to an IMAP folder |
| `git p4` | Import from and submit to Perforce |
| `git quiltimport` | Apply a quilt patchset onto the current branch |
| `git request-pull` | Generate a summary of pending changes |
| `git send-email` | Send a collection of patches as emails |
| `git svn` | Bidirectional operation with Subversion |

## Plumbing (Low-Level) Commands

Stable interfaces intended for scripts.

### Manipulation

| Command | Purpose |
|---------|---------|
| `git apply` | Apply a patch to files and/or the index |
| `git checkout-index` | Copy files from the index to the working tree |
| `git commit-graph` | Write and verify commit-graph files |
| `git commit-tree` | Create a new commit object |
| `git hash-object` | Compute object ID, optionally create object from a file |
| `git index-pack` | Build pack index for an existing pack |
| `git merge-file` | Run a three-way file merge |
| `git merge-index` | Run a merge for files needing merging |
| `git mktag` | Create a tag object with extra validation |
| `git mktree` | Build a tree object from ls-tree formatted text |
| `git multi-pack-index` | Write and verify multi-pack-indexes |
| `git pack-objects` | Create a packed archive of objects |
| `git prune-packed` | Remove loose objects already in packs |
| `git read-tree` | Read tree information into the index |
| `git symbolic-ref` | Read, modify and delete symbolic refs |
| `git unpack-objects` | Unpack objects from a packed archive |
| `git update-index` | Register working tree file contents in the index |
| `git update-ref` | Update the object name stored in a ref safely |
| `git write-tree` | Create a tree object from the current index |

### Interrogation

| Command | Purpose |
|---------|---------|
| `git cat-file` | Contents or details of repository objects |
| `git cherry` | Find commits yet to be applied to upstream |
| `git diff-files` | Compare working tree and index |
| `git diff-index` | Compare a tree to the working tree or index |
| `git diff-tree` | Compare blobs found via two tree objects |
| `git for-each-ref` | Output information on each ref |
| `git for-each-repo` | Run a Git command on a list of repositories |
| `git get-tar-commit-id` | Extract commit ID from a git-archive archive |
| `git ls-files` | Information about files in the index and working tree |
| `git ls-remote` | List references in a remote repository |
| `git ls-tree` | List contents of a tree object |
| `git merge-base` | Find common ancestors for a merge |
| `git name-rev` | Find symbolic names for given revs |
| `git pack-redundant` | Find redundant pack files |
| `git rev-list` | List commit objects in reverse chronological order |
| `git rev-parse` | Pick out and massage parameters |
| `git show-index` | Show packed archive index |
| `git show-ref` | List references in a local repository |
| `git unpack-file` | Create a temp file with a blob's contents |
| `git var` | Show a Git logical variable |
| `git verify-pack` | Validate packed archive files |

Interrogation commands do not touch working tree files.

### Syncing Repositories

| Command | Purpose |
|---------|---------|
| `git daemon` | Simple server for Git repositories |
| `git fetch-pack` | Receive missing objects from another repository |
| `git http-backend` | Server-side Git over HTTP |
| `git send-pack` | Push objects over Git protocol |
| `git update-server-info` | Update auxiliary info for dumb servers |

Helpers (not normally run directly): `git http-fetch`, `git http-push`,
`git receive-pack`, `git shell`, `git upload-archive`, `git upload-pack`.

### Internal Helpers

| Command | Purpose |
|---------|---------|
| `git check-attr` | Display gitattributes information |
| `git check-ignore` | Debug gitignore / exclude files |
| `git check-mailmap` | Show canonical names and emails |
| `git check-ref-format` | Ensure a ref name is well formed |
| `git column` | Display data in columns |
| `git credential` | Retrieve and store user credentials |
| `git credential-cache` | Temporarily store passwords in memory |
| `git credential-store` | Store credentials on disk (plaintext) |
| `git fmt-merge-msg` | Produce a merge commit message |
| `git hook` | Run git hooks |
| `git interpret-trailers` | Add or parse trailers in commit messages |
| `git mailinfo` | Extract patch and authorship from an e-mail |
| `git mailsplit` | Simple mbox splitter |
| `git merge-one-file` | Helper for git-merge-index |
| `git patch-id` | Compute unique ID for a patch |
| `git stripspace` | Remove unnecessary whitespace |

## Guides (`git help <guide>`)

| Guide | Topic |
|-------|-------|
| `gittutorial`, `gittutorial-2` | Tutorial introduction |
| `giteveryday` | Useful minimum set of commands |
| `gitworkflows` | Recommended workflows |
| `gitrevisions` | Specifying revisions and ranges |
| `gitglossary` | Glossary |
| `gitfaq` | FAQ |
| `gitcli` | Command-line conventions |
| `gitcredentials` | Providing usernames and passwords |
| `gitsubmodules` | Mounting one repository inside another |
| `gitignore` | Ignore file format |
| `gitattributes` | Per-path attributes |
| `githooks` | Hooks |
| `gitmodules` | Submodule properties |
| `gitmailmap` | Mapping author names/emails |
| `gitrepository-layout` | Repository layout |
| `gitnamespaces` | Namespaces |
| `gitdiffcore` | Tweaking diff output |
| `gitcore-tutorial` | Core tutorial for developers |
| `gitcvs-migration` | Git for CVS users |

## Identifier Terminology

| Term | Meaning |
|------|---------|
| `<object>` | Any object name |
| `<blob>`, `<tree>`, `<commit>` | Object of that type |
| `<tree-ish>` | Tree, commit or tag (dereferenced to a tree) |
| `<commit-ish>` | Commit or tag (dereferenced to a commit) |
| `<type>` | One of blob, tree, commit, tag |
| `HEAD` | Head of the current branch |
| `<tag>` | `refs/tags/<tag>` |
| `<head>` | `refs/heads/<head>` |
