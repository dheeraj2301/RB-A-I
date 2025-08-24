# Git Setup Guide

This guide will help you initialize a Git repository for the RBI Circular Chatbot project and push it to GitHub.

## Initialize Git Repository

1. Navigate to the project root directory:
   ```bash
   cd C:\Users\Admin\Documents\studies\Coding\RBI_chatbot
   ```

2. Initialize a new Git repository:
   ```bash
   git init
   ```

3. Add all files to the staging area:
   ```bash
   git add .
   ```

4. Create the initial commit:
   ```bash
   git commit -m "Initial commit: RBI Circular Chatbot with FastAPI backend and Streamlit frontend"
   ```

## Connect to GitHub

1. Create a new repository on GitHub (do not initialize it with a README, .gitignore, or license)

2. Connect your local repository to the GitHub repository:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/RBI_chatbot.git
   ```

   Replace `YOUR_USERNAME` with your GitHub username.

3. Push the code to GitHub:
   ```bash
   git push -u origin master
   ```

   Or if you're using the `main` branch:
   ```bash
   git push -u origin main
   ```

## Working with Git

### Common Git Commands

- Check status:
  ```bash
  git status
  ```

- View commit history:
  ```bash
  git log
  ```

- Create and switch to a new branch:
  ```bash
  git checkout -b feature/new-feature
  ```

- Switch to an existing branch:
  ```bash
  git checkout branch-name
  ```

- Pull latest changes:
  ```bash
  git pull origin branch-name
  ```

- Push changes:
  ```bash
  git push origin branch-name
  ```

### Best Practices

1. **Commit Often**: Make small, focused commits that address a single issue or feature.

2. **Write Good Commit Messages**: Use clear, descriptive commit messages that explain what changes were made and why.

3. **Use Branches**: Create feature branches for new features or bug fixes.

4. **Pull Before Push**: Always pull the latest changes before pushing to avoid conflicts.

5. **Review Changes**: Before committing, review your changes to ensure you're only committing what you intend to.

## Docker and Git

When working with Docker and Git together:

1. Ensure `.dockerignore` files are properly configured to exclude unnecessary files.

2. Do not commit large binary files or data files to Git. Use `.gitignore` to exclude these.

3. For sensitive information like API keys, use environment variables and never commit them to Git.

4. Consider using Git LFS (Large File Storage) if you need to track large files.

## GitHub Actions (Optional)

You can set up GitHub Actions for continuous integration and deployment:

1. Create a `.github/workflows` directory in your repository.

2. Add workflow files (e.g., `ci.yml`) to define your CI/CD pipelines.

Example workflow for testing:
```yaml
name: CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install pytest
        cd backend
        pip install -r requirements.txt
    - name: Test with pytest
      run: |
        cd backend
        pytest
```
