import argparse
import sys
from repository import Repository

def main():
    parser = argparse.ArgumentParser(description="A simple git CLI tool.")
    subparser = parser.add_subparsers(dest='command', help="available commands")

    # init command
    subparser.add_parser('init', help="Initialize a new git repository")

    # add command
    add_parser = subparser.add_parser('add', help="Add files and directories to the staging area")
    add_parser.add_argument('paths', nargs='+', help="Files and directories to add")

    # commit command

    commit_parser = subparser.add_parser('commit', help="Commit staged changes with a message")
    commit_parser.add_argument('-m', '--message', required=True, help="Commit message")
    commit_parser.add_argument('--author', default="PyGit user <user@pygit.com>", help="Author name and email")


    #checkout command
    checkout_parser = subparser.add_parser('checkout', help="creat a new branch or switch to an existing branch")
    checkout_parser.add_argument('branch', help="Name of the branch to switch to")
    checkout_parser.add_argument('-b', "--create-branch", action='store_true', help="Create and switch to a new branch")

    #branch command

    branch_parser = subparser.add_parser('branch', help="List or manage branches")
    branch_parser.add_argument('name', nargs='?', help="Branch name (optional)")
    branch_parser.add_argument('-d', '--delete', action='store_true', help="Delete the specified branch")


    #log command
    log_parser = subparser.add_parser("log", help="Show commit history")
    log_parser.add_argument("-n", "--max_count", type=int, default=10, help="Limit commit shown")


    #status command

    status_parser = subparser.add_parser("status", help="show repository status")



    
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    repo = Repository()

    try:
        if args.command == 'init':
            if not repo.init():
                print("Repository already exists.")
        elif args.command == 'add':
            if not repo.git_dir.exists():
                print("Not a pygit repository. Please run 'init' first.")
                return
            for path in args.paths:
                repo.add_path(path)
        elif args.command == 'commit':
            if not repo.git_dir.exists():
                print("Not a pygit repository. Please run 'init' first.")
                return
            author = args.author or "PyGit user <user@pygit.com>"
            commit_hash = repo.commit(args.message, author)
        elif args.command == 'checkout':
            if not repo.git_dir.exists():
                print("Not a pygit repository. Please run 'init' first.")
                return
            repo.checkout(args.branch, args.create_branch)
        elif args.command == 'branch':
            if not repo.git_dir.exists():
                print("Not a pygit repository. Please run 'init' first")
                return
            repo.branch(args.name, args.delete)
        elif args.command == "log":
            if not repo.git_dir.exists():
                print("Not a pygit repository. Please run 'init' first")
                return
            repo.log(args.max_count)
        elif args.command == "status":
            if not repo.git_dir.exists():
                print("Not a pygit reository, Please run 'init' first")
                return 
            repo.status()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
