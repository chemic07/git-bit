# 🐍 PyGit - A Lightweight Git Implementation in Python

A minimal, educational implementation of Git's core functionality written in pure Python. PyGit helps you understand how version control systems work under the hood by providing a simplified Git-like experience.

## ✨ Features

- 📦 Initialize repositories
- 📝 Stage files and directories
- 💾 Commit changes with messages
- 🌿 Create and switch between branches
- 📊 View commit history
- 🔍 Check repository status
- 🔄 Checkout different branches

## 🚀 Getting Started

### Prerequisites

- Python 3.7 or higher
- No external dependencies required!

### Installation

1. Clone this repository:

```bash
git clone <repository-url>
cd pygit
```

2. You're ready to go! No installation needed.

## 📖 Usage

### Initialize a Repository

Create a new PyGit repository in the current directory:

```bash
python main.py init
```

This creates a `.pygit` directory to store all version control data.

### Add Files to Staging Area

Stage individual files:

```bash
python main.py add file.txt
```

Stage multiple files:

```bash
python main.py add file1.txt file2.txt folder/
```

Stage entire directories:

```bash
python main.py add src/
```

### Commit Changes

Commit staged changes with a message:

```bash
python main.py commit -m "Your commit message"
```

Specify a custom author:

```bash
python main.py commit -m "Initial commit" --author "John Doe <john@example.com>"
```

### Branch Management

List all branches (current branch marked with `*`):

```bash
python main.py branch
```

Create a new branch:

```bash
python main.py branch feature-branch
```

Delete a branch:

```bash
python main.py branch -d feature-branch
```

### Switch Branches

Switch to an existing branch:

```bash
python main.py checkout main
```

Create and switch to a new branch:

```bash
python main.py checkout -b new-feature
```

### View Commit History

Show the last 10 commits:

```bash
python main.py log
```

Limit the number of commits shown:

```bash
python main.py log -n 5
```

### Check Repository Status

View staged changes, unstaged modifications, and untracked files:

```bash
python main.py status
```

## 🏗️ Architecture

PyGit consists of several core components:

- **`gitObjects.py`**: Base class for all Git objects (blobs, trees, commits)
- **`blob.py`**: Represents file contents
- **`tree.py`**: Represents directory structures
- **`commit.py`**: Represents commits with metadata
- **`repository.py`**: Main repository logic and operations
- **`main.py`**: CLI interface

### Storage Structure

```
.pygit/
├── objects/        # Stores all git objects (blobs, trees, commits)
├── refs/
│   └── heads/      # Branch references
├── HEAD            # Current branch pointer
└── index           # Staging area
```

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Python version and OS

### Suggesting Features

1. Open an issue with the `enhancement` label
2. Describe the feature and its use case
3. Explain why it would be valuable

### Submitting Code

1. **Fork the repository**

2. **Create a feature branch**:

   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make your changes** following these guidelines:

   - Follow PEP 8 style guide
   - Add comments for complex logic
   - Keep functions focused and modular
   - Update tests if applicable

4. **Test your changes**:

   ```bash
   # Initialize a test repo
   python main.py init
   python main.py add test_file.txt
   python main.py commit -m "Test commit"
   python main.py status
   ```

5. **Commit your changes**:

   ```bash
   git commit -m "Add amazing feature"
   ```

6. **Push to your fork**:

   ```bash
   git push origin feature/amazing-feature
   ```

7. **Open a Pull Request** with:
   - Description of changes
   - Related issue numbers
   - Testing steps

### Code Style

- Use 4 spaces for indentation
- Maximum line length: 100 characters
- Use descriptive variable and function names
- Add docstrings to functions and classes

## 📝 Examples

### Complete Workflow

```bash
# Initialize repository
python main.py init

# Create and add files
echo "Hello World" > hello.txt
python main.py add hello.txt

# Commit changes
python main.py commit -m "Add hello.txt"

# Create a new branch
python main.py checkout -b feature

# Make more changes
echo "Feature work" > feature.txt
python main.py add feature.txt
python main.py commit -m "Add feature"

# Check status
python main.py status

# View history
python main.py log

# Switch back to master
python main.py checkout master
```

## ⚠️ Limitations

This is an educational project and not intended for production use:

- No remote repository support
- No merge functionality
- No conflict resolution
- Limited error handling compared to Git
- No support for `.gitignore`
- No staging area reset command

## 📚 Learning Resources

If you're using PyGit to learn about version control:

- [Git Internals Documentation](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain)
- [Git Object Model](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects)
- Understanding SHA-1 hashing
- Tree and blob structures

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Inspired by Git's elegant design
- Built for educational purposes
- Thanks to all contributors!

## 📧 Contact

Have questions or suggestions? Open an issue or reach out!

---

**Happy coding! 🎉**
