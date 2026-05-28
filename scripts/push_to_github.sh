#!/bin/bash

# ANSI Color Codes for Premium UI styling
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
NC='\033[0m' # No Color

clear
echo -e "${PURPLE}${BOLD}========================================================================${NC}"
echo -e "${CYAN}${BOLD}     📝 HANDWRITING COMPARATOR - GITHUB DEPLOYMENT PIPELINE${NC}"
echo -e "${PURPLE}${BOLD}========================================================================${NC}"
echo ""
echo -e "This script will help you package, commit, and push your local"
echo -e "repository to your personal GitHub account in seconds."
echo ""

# Step 1: Ensure Git is Initialized
if [ ! -d ".git" ]; then
    echo -e "${YELLOW}[!] Git repository is not initialized. Initializing now...${NC}"
    git init
    echo -e "${GREEN}[✓] Git repository initialized successfully!${NC}"
else
    echo -e "${GREEN}[✓] Local Git repository detected.${NC}"
fi

# Step 2: Configure Git User Info if missing
git_name=$(git config user.name)
git_email=$(git config user.email)

if [ -z "$git_name" ] || [ -z "$git_email" ]; then
    echo -e "\n${YELLOW}[!] Git author details are missing. Please configure them below:${NC}"
    read -p "Enter your Name: " input_name
    read -p "Enter your Email: " input_email
    git config --global user.name "$input_name"
    git config --global user.email "$input_email"
    echo -e "${GREEN}[✓] Git configuration updated successfully!${NC}"
fi

# Step 3: Check status and stage all files
echo -e "\n${BLUE}[*] Staging files for Git commit...${NC}"
git add .
echo -e "${GREEN}[✓] Staged all source files, templates, dashboards, and tests.${NC}"

# Check if there is anything to commit
if git diff-index --quiet HEAD --; then
    echo -e "${YELLOW}[!] No changes detected to commit. Checking remote configuration...${NC}"
else
    echo -e "\n${BLUE}[*] Making initial Git commit...${NC}"
    read -p "Enter commit message [Default: 'feat: add premium glassmorphic dashboard & FastAPI server']: " commit_msg
    if [ -z "$commit_msg" ]; then
        commit_msg="feat: add premium glassmorphic dashboard & FastAPI server"
    fi
    git commit -m "$commit_msg"
    echo -e "${GREEN}[✓] Committed successfully!${NC}"
fi

# Step 4: Ensure Branch is named 'main'
echo -e "\n${BLUE}[*] Adjusting branch settings...${NC}"
git branch -M main
echo -e "${GREEN}[✓] Branch set to default 'main'.${NC}"

# Step 5: Configure Remote Origin
existing_remote=$(git remote get-url origin 2>/dev/null)

if [ -n "$existing_remote" ]; then
    echo -e "\n${GREEN}[✓] Existing remote repository origin found:${NC}"
    echo -e "    ${BOLD}$existing_remote${NC}"
    read -p "Would you like to keep this remote or update it? (keep/update) [Default: keep]: " remote_choice
    if [ "$remote_choice" == "update" ]; then
        git remote remove origin
        existing_remote=""
    fi
fi

if [ -z "$existing_remote" ]; then
    echo -e "\n${YELLOW}[!] To upload to GitHub, you need to create a blank repository on your account:${NC}"
    echo -e "    1. Open your browser and go to: ${CYAN}https://github.com/new${NC}"
    echo -e "    2. Name your repository: ${BOLD}handwriting-comparator${NC}"
    echo -e "    3. Leave everything else default (${RED}do NOT check Add a README, .gitignore, or License${NC})"
    echo -e "    4. Click 'Create repository'"
    echo ""
    read -p "Paste your GitHub Repository URL (HTTPS or SSH): " repo_url
    
    if [ -z "$repo_url" ]; then
        echo -e "${RED}[error] Repository URL cannot be empty. Setup aborted.${NC}"
        exit 1
    fi
    
    git remote add origin "$repo_url"
    echo -e "${GREEN}[✓] Configured remote origin: $repo_url${NC}"
fi

# Step 6: Push changes to remote origin
echo -e "\n${PURPLE}${BOLD}========================================================================${NC}"
echo -e "${YELLOW}${BOLD}🚀 DEPLOYING TO GITHUB...${NC}"
echo -e "${PURPLE}${BOLD}========================================================================${NC}"
echo -e "Connecting to server and uploading repository branches..."
echo ""

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}${BOLD}✓✓✓ DEPLOYMENT SUCCESSFUL! ✓✓✓${NC}"
    echo -e "Your handwriting comparator project is now live on GitHub! 🌟"
    echo -e "Review it here: ${CYAN}${BOLD}$(git remote get-url origin)${NC}"
    echo ""
else
    echo ""
    echo -e "${RED}[error] Failed to push to GitHub.${NC}"
    echo -e "Common causes: Authentication failure, network issues, or remote repository is not empty."
    echo -e "To try pushing again, run: ${BOLD}git push -u origin main${NC}"
    echo ""
fi
