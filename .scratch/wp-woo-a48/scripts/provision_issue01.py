"""
Automated Provisioner for Issue 01: WordPress + WooCommerce (A4.8)
- Strictly touches ONLY container `th_wp_app` (http://localhost:8080).
- Zero writes to Odoo (`crm_thanhhang`), `docker-compose.yml`, or `output_baocao/`.
- Reads admin credentials from `.env` without printing secrets to logs.
"""

import os
import pathlib
import subprocess
import sys
import time
import urllib.request
import urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[3]
ENV_PATH = ROOT / ".env"
PHP_SEED = ROOT / ".scratch" / "wp-woo-a48" / "scripts" / "setup_wp_woo.php"
IMG_DIR = ROOT / "Hinh_Anh_SanPham_ToiUu"

SEED_IMAGES = [
    "prod-20.jpg",
    "prod-23.jpg",
    "prod-03.jpg",
    "prod-41.jpg",
    "prod-34.jpg",
    "prod-37.jpg",
]


def load_env(path: pathlib.Path) -> dict:
    data = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def run(cmd: list[str], extra_env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    res = subprocess.run(cmd, cwd=str(ROOT), env=env, text=True, capture_output=True, encoding="utf-8", errors="replace")
    if res.stdout:
        print(res.stdout.strip())
    if res.returncode != 0:
        if res.stderr:
            print(res.stderr.strip(), file=sys.stderr)
        if check:
            raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd[:4])}...")
    return res


def wait_for_wp_http(url: str = "http://localhost:8080/wp-admin/install.php", timeout_s: int = 90) -> None:
    print(f"Waiting for WordPress HTTP at {url} ...")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            req = urllib.request.Request(url, method="GET")
            with opener.open(req, timeout=5) as resp:
                if resp.status in (200, 301, 302):
                    print(f"WordPress HTTP ready (status {resp.status}).")
                    return
        except Exception:
            pass
        time.sleep(2)
    raise TimeoutError("Timed out waiting for http://localhost:8080")


def main() -> None:
    env_cfg = load_env(ENV_PATH)
    admin_user = env_cfg.get("WP_ADMIN_USER", "admin_thanhhang")
    admin_pass = env_cfg["WP_ADMIN_PASSWORD"]
    admin_email = env_cfg.get("WP_ADMIN_EMAIL", "24521546@gm.uit.edu.vn")

    wait_for_wp_http()

    print("1. Installing WP-CLI inside th_wp_app ...")
    run([
        "docker", "exec", "th_wp_app", "bash", "-lc",
        "if [ ! -x /usr/local/bin/wp ]; then "
        "curl -fsSL https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar -o /usr/local/bin/wp "
        "&& chmod +x /usr/local/bin/wp; fi && wp --info --allow-root"
    ])

    print("2. Running wp core install (Trầm Hương Thanh Hằng) ...")
    run([
        "docker", "exec",
        "-u", "www-data",
        "-e", f"WP_ADMIN_USER={admin_user}",
        "-e", f"WP_ADMIN_PASS={admin_pass}",
        "-e", f"WP_ADMIN_EMAIL={admin_email}",
        "th_wp_app", "bash", "-lc",
        'cd /var/www/html && '
        'if ! wp core is-installed; then '
        '  wp core install '
        '    --url="http://localhost:8080" '
        '    --title="Trầm Hương Thanh Hằng" '
        '    --admin_user="$WP_ADMIN_USER" '
        '    --admin_password="$WP_ADMIN_PASS" '
        '    --admin_email="$WP_ADMIN_EMAIL" '
        '    --skip-email; '
        'else '
        '  wp user update "$WP_ADMIN_USER" --user_pass="$WP_ADMIN_PASS" --skip-email || true; '
        'fi'
    ])

    print("3. Installing Vietnamese locale, Storefront theme & WooCommerce plugin ...")
    run([
        "docker", "exec", "-u", "www-data", "th_wp_app", "bash", "-lc",
        "cd /var/www/html && "
        "wp language core install vi && wp site switch-language vi && "
        "wp theme install storefront --activate && "
        "wp plugin install woocommerce --activate && "
        "wp language plugin install woocommerce vi || true && "
        "wp language theme install storefront vi || true"
    ])

    print("4. Copying 6 product images & setup_wp_woo.php into th_wp_app ...")
    run(["docker", "exec", "th_wp_app", "mkdir", "-p", "/tmp/th_seed_images"])
    for img_name in SEED_IMAGES:
        src = IMG_DIR / img_name
        if not src.exists():
            raise FileNotFoundError(f"Missing product image: {src}")
        run(["docker", "cp", str(src), f"th_wp_app:/tmp/th_seed_images/{img_name}"])
    run(["docker", "cp", str(PHP_SEED), "th_wp_app:/tmp/setup_wp_woo.php"])
    run(["docker", "exec", "th_wp_app", "chown", "-R", "www-data:www-data", "/tmp/th_seed_images", "/tmp/setup_wp_woo.php"])

    print("5. Executing setup_wp_woo.php via WP-CLI ...")
    run([
        "docker", "exec", "-u", "www-data", "th_wp_app", "bash", "-lc",
        "cd /var/www/html && wp eval-file /tmp/setup_wp_woo.php && wp rewrite structure '/%postname%/' --hard && wp rewrite flush --hard"
    ])

    print("6. Ensuring Apache .htaccess rewrite rules & cleaning temporary seed files ...")
    htaccess = (
        "# BEGIN WordPress\n"
        "<IfModule mod_rewrite.c>\n"
        "RewriteEngine On\n"
        "RewriteRule .* - [E=HTTP_AUTHORIZATION:%{HTTP:Authorization}]\n"
        "RewriteBase /\n"
        "RewriteRule ^index\\.php$ - [L]\n"
        "RewriteCond %{REQUEST_FILENAME} !-f\n"
        "RewriteCond %{REQUEST_FILENAME} !-d\n"
        "RewriteRule . /index.php [L]\n"
        "</IfModule>\n"
        "# END WordPress\n"
    )
    run([
        "docker", "exec", "-e", f"HTACCESS_BODY={htaccess}", "th_wp_app", "bash", "-lc",
        'printf "%s" "$HTACCESS_BODY" > /var/www/html/.htaccess && '
        'chown www-data:www-data /var/www/html/.htaccess && '
        'chown -R www-data:www-data /var/www/html/wp-content && '
        'rm -rf /tmp/th_seed_images /tmp/setup_wp_woo.php'
    ])
    print("Provisioning completed cleanly.")


if __name__ == "__main__":
    main()
