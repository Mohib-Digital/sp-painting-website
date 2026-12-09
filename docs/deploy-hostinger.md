# Deploying from GitHub to Hostinger (SSH)

Only relevant after the client approves a design AND Mohib explicitly approves touching the client hosting.
Never store hosting credentials, SSH keys or passwords in this (public) repo.

## One-time setup (once client shares hosting access)
1. hPanel → **Advanced → SSH Access** → enable, note host, port (usually 65002) and username.
2. Connect: `ssh -p 65002 USER@HOST`
3. Create a deploy key on the server and add it to the GitHub repo (Settings → Deploy keys, read-only):
   ```bash
   ssh-keygen -t ed25519 -C "hostinger-deploy" -f ~/.ssh/github_deploy -N ""
   cat ~/.ssh/github_deploy.pub
   printf 'Host github.com\n  IdentityFile ~/.ssh/github_deploy\n' >> ~/.ssh/config
   ```
4. Clone outside `public_html` (keeps docs/screenshots off the web):
   ```bash
   cd ~ && git clone git@github.com:Mohib-Digital/sp-painting-website.git
   ```

## Showing the HTML samples on a sub-folder (optional)
```bash
mkdir -p ~/domains/sppaintingremodeling.com.au/public_html/samples
rsync -a --delete ~/sp-painting-website/samples/ ~/domains/sppaintingremodeling.com.au/public_html/samples/
```
Then share `https://sppaintingremodeling.com.au/samples/` with the client. Remove it after approval.

## Updating
```bash
cd ~/sp-painting-website && git pull && rsync -a --delete samples/ ~/domains/sppaintingremodeling.com.au/public_html/samples/
```

## Final WordPress build
The approved concept is rebuilt in WordPress + Elementor. Keep in Git: child theme, Elementor template
exports (`.json`), custom CSS and any custom plugin code. Do **not** commit `wp-config.php`, uploads or backups.

## Free up space on Hostinger first
- hPanel → Files → **Disk usage**: delete old backups, unused sites, `.zip` files, cache folders.
- WordPress: remove unused themes/plugins, clear LiteSpeed cache, delete old revisions.
