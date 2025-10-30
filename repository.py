import json
from pathlib import Path
import time
from typing import Dict, List, Optional
from blob import Blob
from commit import Commit
from gitObjects import GitObject
from tree import Tree


class Repository:
    #region init
    def __init__(self, path="."):
        self.path = Path(path).resolve()
        self.git_dir = self.path / ".pygit"
        self.objects_dir = self.git_dir / "objects"
        self.refs_dir = self.git_dir / "refs"
        self.heads_dir = self.refs_dir / "heads"
        self.head_file = self.git_dir / "HEAD"
        self.index_file = self.git_dir / "index"

    def init(self) -> bool:
        if self.git_dir.exists():
            return False

        self.git_dir.mkdir()
        self.objects_dir.mkdir(parents=True)
        self.refs_dir.mkdir(parents=True)
        self.heads_dir.mkdir(parents=True)
        self.save_index({})
        self.head_file.write_text("ref: refs/heads/master\n")
        print(f"Initialized empty pygit repository in {self.git_dir}")
        return True

    #endregion
    def add_path(self, path: str) -> None:
        full_path = self.path / path
        if not full_path.exists():
            raise FileNotFoundError(f"Path '{path}' does not exist.")
        if full_path.is_file():
            self._add_file(path)
        elif full_path.is_dir():
            self.add_directory(path)

    def load_object(self, obj_hash: str) -> GitObject:
        obj_dir = self.objects_dir / obj_hash[:2]
        obj_file = obj_dir / obj_hash[2:]
        if not obj_file.exists():
            raise FileNotFoundError(f"Object '{obj_hash}' not found.")
        return GitObject.deserialize(obj_file.read_bytes())

    def create_tree_from_index(self) -> str:
        index = self.load_index()
        if not index:
            tree = Tree()
            return self.store_object(tree)

        dirs = {}
        files = {}

        for file_path, blob_hash in index.items():
            parts = file_path.split('/')
            if len(parts) == 1:
                files[parts[0]] = blob_hash
            else:
                dir_name = parts[0]
                if dir_name not in dirs:
                    dirs[dir_name] = {}
                current = dirs[dir_name]
                for part in parts[1:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                current[parts[-1]] = blob_hash

        def create_tree_recursive(entries_dict: Dict):
            tree = Tree()
            for name, blob_hash in entries_dict.items():
                if isinstance(blob_hash, str):
                    tree.add_entry("100644", name, blob_hash)
                elif isinstance(blob_hash, dict):
                    sub_tree_hash = create_tree_recursive(blob_hash)
                    tree.add_entry("40000", name, sub_tree_hash)
            return self.store_object(tree)

        root_entries = {**files}
        for dir_name, dir_content in dirs.items():
            root_entries[dir_name] = dir_content
        return create_tree_recursive(root_entries)

    def get_current_branch(self) -> str:
        if not self.head_file.exists():
            return "master"
        head_content = self.head_file.read_text().strip()
        if head_content.startswith("ref: refs/heads/"):
            return head_content[16:]
        return "HEAD"

    def get_branch_commit(self, branch: str) -> str:
        branch_file = self.heads_dir / branch
        if branch_file.exists():
            return branch_file.read_text().strip()
        return None

    def set_branch_commit(self, branch: str, commit_hash: str) -> None:
        branch_file = self.heads_dir / branch
        branch_file.write_text(commit_hash + "\n")
    

    def build_index_from_tree(self, tree_hash: str, prefix: str = ""):
        index = {}

        try:
            tree_obj = self.load_object(tree_hash)
            tree = Tree.from_content(tree_obj.content)


            for mode, name, obj_hash in tree.entries:
                full_name = f"{prefix}{name}"
                if mode.startswith("100"):
                    index[full_name] = obj_hash
                elif mode.startswith("400"):
                    sub_index = self.get_files_from_tree_recursive(obj_hash, f"{full_name}")
                    
                    index.update(sub_index)
        except Exception as e :
            print(f"Warning, Could not read the index tree{tree_hash}:{e}")
        
        return index

    #get all files from working dic
    def get_all_files(self) -> List[Path]:
        files = []

        for item in self.path.rglob("*"):
            if ".pygit" in item.parts:
                continue

            if item.is_file():
                files.append(item)

        return files
    #region status
    def status(self):
        # What branch are we on
        current_branch = self.get_current_branch()
        print(f"On branch {current_branch}")

        # Load current index
        index = self.load_index()

        # Get last commit hash for current branch
        current_commit_hash = self.get_branch_commit(current_branch)

        last_index_files = {}
        if current_commit_hash:
            try:
                commit_obj = self.load_object(current_commit_hash)
                commit = Commit.from_content(commit_obj.content)
                if commit.tree_hash:
                    last_index_files = self.build_index_from_tree(commit.tree_hash)
            except Exception as e:
                print(f"Warning: Failed to load previous commit data: {e}")
                last_index_files = {}

        # Gather all files from working directory
        working_files = {}
        for item in self.get_all_files():
            rel_path = str(item.relative_to(self.path))
            try:
                content = item.read_bytes()
                blob = Blob(content)
                working_files[rel_path] = blob.hash()
            except Exception:
                continue

        staged_files = []
        unstaged_files = []
        untracked_files = []
        deleted_files = []

        # Compare index with last commit’s files
        all_files = set(index.keys()) | set(last_index_files.keys())

        for file_path in all_files:
            index_hash = index.get(file_path)
            last_index_hash = last_index_files.get(file_path)

            if index_hash and not last_index_hash:
                staged_files.append(("new file", file_path))
            elif index_hash and last_index_hash and index_hash != last_index_hash:
                staged_files.append(("modified", file_path))
            elif not index_hash and last_index_hash:
                staged_files.append(("deleted", file_path))

        # Print staged changes
        if staged_files:
            print("\nChanges to be committed:\n")
            for status, file_path in sorted(staged_files):
                print(f"   {status:10} {file_path}")
        else:
            print("\nNo changes to be committed.")

        # Files modified but not staged
        for file_path in working_files:
            if file_path in index and working_files[file_path] != index[file_path]:
                unstaged_files.append(file_path)

        if unstaged_files:
            print("\nChanges not staged for commit:\n")
            for file_path in sorted(unstaged_files):
                print(f"   modified: {file_path}")

        # Untracked files
        for file_path in working_files:
            if file_path not in index and file_path not in last_index_files:
                untracked_files.append(file_path)

        if untracked_files:
            print("\nUntracked files:\n")
            for file_path in sorted(untracked_files):
                print(f"   {file_path}")

        # Deleted files
        for file_path in index:
            if file_path not in working_files:
                deleted_files.append(file_path)

        if deleted_files:
            print("\nDeleted files:\n")
            for file_path in sorted(deleted_files):
                print(f"   {file_path}")

        # Clean working directory
        if not staged_files and not unstaged_files and not untracked_files and not deleted_files:
            print("\nNothing to commit, working tree clean.")

    #endregion
    #region branch
    def branch(self, branch_name: str = None, delete: bool = False):
        # delete a branch by name
        if delete and branch_name:
            branch_file = self.heads_dir / branch_name  # <-- fixed wrong path
            if branch_file.exists():
                branch_file.unlink()
                print(f"Branch '{branch_name}' deleted")
            else:
                print(f"Branch '{branch_name}' not found")
            return

        # get current branch
        current_branch = self.get_current_branch()  # <-- fixed: call method properly

        # create a new branch
        if branch_name and not delete:
            current_commit = self.get_branch_commit(current_branch)
            if current_commit:
                self.set_branch_commit(branch_name, current_commit)
                print(f"Created new branch '{branch_name}'")
            else:
                print("No commits yet, cannot create a new branch.")
            return

        # list branches
        branches = []
        for branch_file in self.heads_dir.iterdir():
            if branch_file.is_file() and not branch_file.name.startswith("."):
                branches.append(branch_file.name)

        for branch in sorted(branches):
            current_marker = "*" if branch == current_branch else " "
            print(f"{current_marker} {branch}")
    #endregion
    #region log
    def log(self, max_count: int = 10):
        current_branch = self.get_current_branch()
        commit_hash = self.get_branch_commit(current_branch)

        if not commit_hash:
            print("No commits yet")
            return 

        count = 0

        while commit_hash and  count < max_count:
            commit_obj = self.load_object(commit_hash)
            commit = Commit.from_content(commit_obj.content)

            print(f"commit {commit_hash}")
            print(f"Author: {commit.author}")
            print(f"Date: {time.ctime(commit.timestamp)}")
            print(f"\n    {commit.message}\n")

            commit_hash = commit.parent_hashes[0] if commit.parent_hashes else None
            count += 1 
    #endregion
    #region commit
    def commit(self, message: str, author: str = "PyGit User <user@pygit.com>") -> str:
        tree_hash = self.create_tree_from_index()
        current_branch = self.get_current_branch()
        parent_commit = self.get_branch_commit(current_branch)
        parent_hashes = [parent_commit] if parent_commit else []

        index = self.load_index()
        if not index:
            print("No changes to commit.")
            return None

        if parent_commit:
            parent_git_commit_obj = self.load_object(parent_commit)
            parent_commit_data = Commit.from_content(parent_git_commit_obj.content)
            if tree_hash == parent_commit_data.tree_hash:
                print("No changes to commit. working tree clean.")
                return None

        commit = Commit(
            tree_hash=tree_hash,
            parent_hashes=parent_hashes,
            author=author,
            committer=author,
            message=message,
            timestamp=None
        )

        commit_hash = self.store_object(commit)
        self.set_branch_commit(current_branch, commit_hash)

        self.save_index({})
        print(f"Committed to {current_branch} with hash {commit_hash}")
        return commit_hash
    #endregion
    def get_files_from_tree_recursive(self, tree_hash: str, prefix: str = "") -> set:
        files = set()

        try:
            tree_obj = self.load_object(tree_hash)
            tree = Tree.from_content(tree_obj.content)
            for mode, name, obj_hash in tree.entries:
                full_name = f"{prefix}{name}"
                if mode.startswith("100"):  # file
                    files.add(full_name)
                elif mode.startswith("400"):  # directory
                    # Recursively collect all files in subdirectories
                    subtree_files = self.get_files_from_tree_recursive(obj_hash, f"{full_name}/")
                    files.update(subtree_files)
        except Exception as e:
            print(f"Warning: Unable to read tree {tree_hash}: {e}")

        return files
    
    #region checkout
    def checkout(self, branch: str, create_branch: bool = False) -> None:
        previous_branch = self.get_current_branch()
        files_to_clear = set()
        try:
            previous_commit_hash = self.get_branch_commit(previous_branch)
            if previous_commit_hash:
                previous_commit_obj = self.load_object(previous_commit_hash)
                prev_commit = Commit.from_content(previous_commit_obj.content)
                if prev_commit:
                    files_to_clear = self.get_files_from_tree_recursive(prev_commit.tree_hash)
        except Exception:
            files_to_clear = set()


        branch_file = self.heads_dir / branch
        if not branch_file.exists():
            if create_branch:
                
                if previous_commit_hash:
                    self.set_branch_commit(branch, previous_commit_hash)
                    print(f"Created new branch '{branch}'")
                else:
                    print(f"Cannot create branch '{branch}' as there is no commit to base it on.")
                    return
                self.head_file.write_text(f"ref: refs/heads/{branch}\n")

            else:
                print(f"Branch '{branch}' does not exist.") 
                print("Use 'python main.py checkout -b {branch}' to creat a new branch.") 

        self.head_file.write_text(f"ref: refs/heads/{branch}\n")


        #restore working directory
        self.restore_working_directory(branch, files_to_clear)
        print(f"Switched to branch '{branch}'")
    #endregion
    #rgion restore_work_dic
    def restore_working_directory(self, branch: str, files_to_clear:set) -> None:
        target_commit_hash = self.get_branch_commit(branch)
        if not target_commit_hash:
            return
        
        # remove previous tracked files previously branch
        for rel_path in sorted(files_to_clear):
            file_path = self.path / rel_path
            try:
                if file_path.exists() and file_path.is_file():
                    file_path.unlink()
            except Exception as e:
                print(f"Warning: Unable to delete file {file_path}: {e}")
        target_commit_obj = self.load_object(target_commit_hash)
        target_commit = Commit.from_content(target_commit_obj.content)

        if target_commit.tree_hash:
            self.restore_tree(target_commit.tree_hash, self.path)
        
        self.save_index({})

    #endreigon
    #region helper
    def restore_tree(self, tree_hash: str, path: Path) -> None:
        tree_obj = self.load_object(tree_hash)
        tree = Tree.from_content(tree_obj.content)
        for mode, name, obj_hash in tree.entries:
            file_path = self.path / name
            if mode.startswith("100"):  # file
                blob_obj = self.load_object(obj_hash)
                blob = Blob(blob_obj.content)
                file_path.write_bytes(blob.content)
            elif mode.startswith("400"):  # directory
                file_path.mkdir(exist_ok=True)
                subtree_files = self.restore_tree(obj_hash, file_path)


    def add_directory(self, path: str) -> None:
        full_dir_path = self.path / path
        if not full_dir_path.is_dir():
            raise NotADirectoryError(f"Path '{path}' is not a directory.")
        index = self.load_index()
        added_count = 0
        for file_path in full_dir_path.rglob('*'):
            if ".pygit" in file_path.parts:
                continue
            if file_path.is_file():
                content = file_path.read_bytes()
                blob = Blob(content)
                blob_hash = self.store_object(blob)
                rel_path = str(file_path.relative_to(self.path))
                index[rel_path] = blob_hash
                added_count += 1
        self.save_index(index)
        if added_count > 0:
            print(f"Added {added_count} files from directory '{path}'")
        else:
            print(f"Directory '{path}' already up to date.")

    def _add_file(self, path: str) -> None:
        full_file_path = self.path / path
        if not full_file_path.exists():
            raise FileNotFoundError(f"Path '{path}' does not exist.")
        content = full_file_path.read_bytes()
        blob = Blob(content)
        blob_hash = self.store_object(blob)
        index = self.load_index()
        index[path] = blob_hash
        self.save_index(index)
        print(f"Added '{path}'")

    def store_object(self, obj: GitObject) -> str:
        obj_hash = obj.hash()
        obj_dir = self.objects_dir / obj_hash[:2]
        obj_file = obj_dir / obj_hash[2:]
        if not obj_dir.exists():
            obj_dir.mkdir(parents=True)
        if not obj_file.exists():
            obj_file.write_bytes(obj.serialize())
        return obj_hash

    def load_index(self) -> Dict[str, str]:
        if not self.index_file.exists():
            return {}
        try:
            return json.loads(self.index_file.read_text())
        except json.JSONDecodeError:
            return {}

    def save_index(self, index: Dict[str, str]) -> None:
        self.index_file.write_text(json.dumps(index, indent=2))
    #endregion