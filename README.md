# SUPPZONE Odoo local setup

This repository runs the SUPPZONE Odoo Community add-on in Docker Compose on Windows with Docker Desktop or on Linux with Docker Compose.

## Prerequisites

- Docker Desktop with the Linux engine on Windows, or Docker Engine and the Compose plugin on Linux
- Git
- At least 6 GB of memory available to Docker for the first module install

The Odoo image is pinned to `odoo:20.0-20261215` and PostgreSQL to `postgres:18.7-trixie`, each by registry digest in `.env.example`. This project targets Odoo Community 20.0 and PostgreSQL 18. The [official Odoo 20.0 installation requirements](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html) support PostgreSQL 16 and later. The Odoo image is published by the [official Odoo image project](https://hub.docker.com/_/odoo/). `app_one` depends on Odoo's built-in `payment_demo` module for its non-live Demo checkout option.

The existing VM's precise Odoo Git commit is not recorded in this repository. Your screenshot confirms Ubuntu 24.04.4 LTS, which identifies the operating system but not the Odoo source revision. On the VM, run these commands from the Odoo source directory and retain the output with the backup:

```sh
git rev-parse HEAD
git describe --tags --always --dirty
git status --short
```

The Compose setup uses the official Odoo 20.0 image pinned in `.env.example`. If the VM checkout has local Odoo source changes, or uses Enterprise/private add-ons, those are not included in this Community image. Keep the exact source revision and add-on list with the backup before restoring it.

## Fresh setup

These commands create a new database named `suppzone`. They do not reuse or overwrite the VM database.

Copy the environment template and set a private PostgreSQL password.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
notepad .env
```

Linux:

```sh
cp .env.example .env
chmod 600 .env
nano .env
```

Change `POSTGRES_PASSWORD` in `.env`, then pull the pinned images and start PostgreSQL.

```sh
docker compose pull
docker compose up -d db
```

Create the empty database and install Odoo base plus `app_one` and its declared dependencies.

Windows PowerShell:

```powershell
docker compose exec db createdb -U suppzone --owner=suppzone --encoding=UTF8 suppzone
docker compose run --rm odoo odoo --database=suppzone --init=base,app_one --without-demo=True --stop-after-init
Get-Content -LiteralPath .\scripts\setup_catalog.py -Raw | docker compose run --rm -T odoo odoo shell --database=suppzone --no-http
Get-Content -LiteralPath .\scripts\setup_checkout_methods.py -Raw | docker compose run --rm -T odoo odoo shell --database=suppzone --no-http
docker compose up -d odoo
```

Linux:

```sh
docker compose exec db createdb -U suppzone --owner=suppzone --encoding=UTF8 suppzone
docker compose run --rm odoo odoo --database=suppzone --init=base,app_one --without-demo=True --stop-after-init
docker compose run --rm -T odoo odoo shell --database=suppzone --no-http < scripts/setup_catalog.py
docker compose run --rm -T odoo odoo shell --database=suppzone --no-http < scripts/setup_checkout_methods.py
docker compose up -d odoo
```

The catalog command is safe to repeat on an empty database. It refuses to change the company settings after sales orders or accounting entries exist. It replaces the placeholder products with Creatine Ganic, Whey Protein, Pre-Workout, Smart Shaker, and Gift Card. It sets the company and website currency to Egyptian pounds, uses the reference site's categories and descriptions, and applies the listed 10% Creatine and Whey discounts. It also updates the default company contact details to the public SUPPZONE details from the reference site. Product photos are packaged under `custom_addons/app_one/static/src/img`. The public Creatine page's two visible reviews are carried over with reviewer first names and without their email addresses. Product detail pages use Odoo's native alternative-products section, the header links to Wishlist, and the built-in Donation item stays unpublished.

Open [http://localhost:8069](http://localhost:8069) for the SUPPZONE homepage, [http://localhost:8069/shop](http://localhost:8069/shop) for the shop, and [http://localhost:8069/categories](http://localhost:8069/categories) for the category page. Open [http://localhost:8069/web/login](http://localhost:8069/web/login) for the backend. A command-line-created local database starts with the standard `admin` / `admin` login. Change that password after the first login. PostgreSQL is not published on a host port, and Odoo is bound to localhost.

The catalog is ready when the setup command prints `SUPPZONE catalog ready: 5 published products, live categories, EGP website prices, related products, and Creatine reviews.` Checkout is ready when its setup command prints `SUPPZONE checkout ready: Standard delivery (57 LE), Pick up in store (free), Demo (test mode), and Cash on Delivery.` Standard delivery matches the old site's 57 LE rate, and pickup is free. Demo uses Odoo's simulated test provider and does not process real payments. Cash on Delivery is a manual payment option.

Confirm the product images on `/shop`, then open the Categories and Wishlist links and check a product's related products and Reviews sections. At checkout, verify the two delivery choices and two payment options. The four Supplement records remain Draft with zero stock until actual inventory is entered. Shop items are kept independent of those inventory records, so the catalog does not present fabricated stock quantities.

### Supplement inventory workflow

New supplement records start in Draft. To move one to In Stock, link its shop product, enter a positive stock quantity, leave Available enabled, and select **Put In Stock**. The item is then published in the shop. Select **Mark Sold Out** to set its stock to zero, disable availability, and unpublish the linked shop product. After entering new stock, select **Restock** to return a sold-out item to In Stock. If stock is changed to zero while an item is in stock, Odoo moves it to Sold Out automatically. **Return to Draft** withdraws the linked product and keeps its current stock count. Invalid transitions, negative stock, and unlinking a shop product while In Stock are rejected.

## Isolated acceptance test

Run write tests in a separate Compose project and database. This keeps the default `suppzone` database and its volumes separate. Stop another project first if it is using port 8069. The test database name is `suppzone_audit`.

```sh
docker compose -p suppzone-audit up -d --wait db
docker compose -p suppzone-audit exec db createdb -U suppzone --owner=suppzone --encoding=UTF8 suppzone_audit
docker compose -p suppzone-audit run --rm odoo odoo --database=suppzone_audit --init=base,app_one --without-demo=True --stop-after-init
```

Create the storefront catalog and checkout methods before starting Odoo.

Windows PowerShell:

```powershell
Get-Content -LiteralPath .\scripts\setup_catalog.py -Raw | docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http
Get-Content -LiteralPath .\scripts\setup_checkout_methods.py -Raw | docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http
```

Linux:

```sh
docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http < scripts/setup_catalog.py
docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http < scripts/setup_checkout_methods.py
```

The test database should print the same five-products-ready message as the fresh-setup catalog command above. Start Odoo after this command with `docker compose -p suppzone-audit up -d --wait odoo`.

`app_one` already installs Odoo's non-live Demo provider through its declared dependency. The checkout setup command above publishes Demo, Cash on Delivery, Standard delivery, and Pick up in store.

Windows PowerShell:

```powershell
Get-Content -LiteralPath .\scripts\prepare_test_checkout.py -Raw | docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http
```

Linux:

```sh
docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http < scripts/prepare_test_checkout.py
```

The verification script checks that the two delivery methods and both payment options are published, and that Demo remains in non-live mode. At `/shop`, add a catalog product, adjust its quantity, and remove it to exercise the cart controls. Save and reopen a wishlist item. For checkout, use synthetic contact information ending in `.invalid`, select either Standard delivery or Pick up in store, and choose Demo's Successful status. The confirmation page is the point at which this local test order is complete. This is a simulated payment and does not charge a card or dispatch a shipment.

After the test order exists, create one stale website cart and read the real dashboard metrics through Odoo:

Windows PowerShell:

```powershell
Get-Content -LiteralPath .\scripts\prepare_dashboard_test_cart.py -Raw | docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http
Get-Content -LiteralPath .\scripts\verify_dashboard_metrics.py -Raw | docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http
```

Linux:

```sh
docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http < scripts/prepare_dashboard_test_cart.py
docker compose -p suppzone-audit run --rm -T odoo odoo shell --database=suppzone_audit --no-http < scripts/verify_dashboard_metrics.py
```

To verify the deliberate upgrade path on that same isolated test database, stop Odoo, upgrade `app_one`, and start it again:

```sh
docker compose -p suppzone-audit stop odoo
docker compose -p suppzone-audit run --rm odoo odoo --database=suppzone_audit --update=app_one --stop-after-init
docker compose -p suppzone-audit up -d --wait odoo
```

Run `verify_dashboard_metrics.py` again after the upgrade and after the restart.

Open `http://localhost:8069/web/login?db=suppzone_audit` and use **Supplement Store → Dashboard**. On this fresh test database the login is `admin` / `admin` until changed. The dashboard's top products count summed quantities from confirmed (`sale` or `done`) order lines, excluding delivery lines. The abandoned-cart metric counts website quotations in draft state with at least one line and an order date older than the website's `cart_abandoned_delay`, which defaults to one hour when unset. The fixture script creates one such two-unit Whey Protein cart with synthetic `.invalid` contact data. It is safe to rerun while the fixture remains a draft.

Restarting preserves the acceptance database and filestore because both use named volumes:

```sh
docker compose -p suppzone-audit restart
```

Refresh the homepage, `/shop`, and the dashboard to confirm the catalog, image data, order, and metrics remain available. Stop the isolated test stack without deleting its data using `docker compose -p suppzone-audit stop`.

## Restore an existing Ubuntu project

Restore the database and its matching filestore together. Do not restore only one of them. The commands below retain the database name `ubuntu`, create a separate Compose project with fresh named volumes, and refuse to overwrite a database that already exists there. Stop any other local Compose project first because it also uses port 8069.

### Create the private backup on the Ubuntu VM

Run as the same Linux account used by the Odoo source instance. Stop the Odoo process serving `ubuntu` while collecting both files so database changes and filestore attachments stay in step. If it runs in a terminal, stop it there and start it again after the backup. If a service manager controls it, use that installation's actual service name. Keep PostgreSQL running. If Odoo's configuration sets a custom `data_dir`, export that value instead of the default shown here.

```sh
ODOO_DATA_DIR="${ODOO_DATA_DIR:-$HOME/.local/share/Odoo}"
BACKUP_DIR="$HOME/suppzone-backup"
mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"
test -d "$ODOO_DATA_DIR/filestore/ubuntu"
sudo -u postgres pg_dump --format=custom --no-owner --no-acl ubuntu > "$BACKUP_DIR/ubuntu.dump"
tar --create --gzip --file="$BACKUP_DIR/ubuntu-filestore.tar.gz" --directory="$ODOO_DATA_DIR/filestore/ubuntu" .
sha256sum "$BACKUP_DIR/ubuntu.dump" "$BACKUP_DIR/ubuntu-filestore.tar.gz"
```

Copy both backup files and their SHA-256 values to the machine running Compose using your private transfer method. Do not commit them. Put the two files under `private-backups` in this checkout. That directory is ignored by Git.

Check the copied file hashes against the values from the VM. In PowerShell, run `Get-FileHash .\private-backups\ubuntu.dump -Algorithm SHA256` and repeat for `ubuntu-filestore.tar.gz`. On Linux, run `sha256sum private-backups/ubuntu.dump private-backups/ubuntu-filestore.tar.gz`.

### Restore on Windows or Linux

Ensure `.env` exists and contains the same image and database settings used for a fresh setup. Then run:

```sh
docker compose -p suppzone-existing up -d db
docker compose -p suppzone-existing cp private-backups/ubuntu.dump db:/tmp/ubuntu.dump
docker compose -p suppzone-existing exec db createdb -U suppzone --owner=suppzone --encoding=UTF8 ubuntu
docker compose -p suppzone-existing exec db pg_restore --username=suppzone --dbname=ubuntu --no-owner --no-acl --exit-on-error /tmp/ubuntu.dump
docker compose -p suppzone-existing up -d odoo
docker compose -p suppzone-existing cp private-backups/ubuntu-filestore.tar.gz odoo:/tmp/ubuntu-filestore.tar.gz
docker compose -p suppzone-existing exec odoo mkdir -p /var/lib/odoo/filestore/ubuntu
docker compose -p suppzone-existing exec odoo tar --extract --gzip --file=/tmp/ubuntu-filestore.tar.gz --directory=/var/lib/odoo/filestore/ubuntu
docker compose -p suppzone-existing exec --user root odoo chown -R odoo:odoo /var/lib/odoo/filestore/ubuntu
docker compose -p suppzone-existing restart odoo
```

If `createdb` reports that `ubuntu` already exists, stop and inspect that restore project's data. Do not drop or replace it. The separate `suppzone-existing` project keeps the normal `suppzone` volumes untouched. After restore, use [http://localhost:8069](http://localhost:8069) and select `ubuntu` at login if prompted.

### Deliberate module upgrade

The restore commands do not upgrade modules. This repository contains no database migration scripts. Keep any private migration files under `private-migrations`, which is ignored by Git. Before upgrading, confirm the database was created by the same Odoo major version. First take another matching database and filestore backup. Then stop Odoo, run the upgrade against the database, and start Odoo again.

For the default Docker database named `suppzone`:

```sh
docker compose stop odoo
docker compose run --rm odoo odoo --database=suppzone --update=app_one --stop-after-init
docker compose up -d odoo
```

For the restored database named `ubuntu`:

```sh
docker compose -p suppzone-existing stop odoo
docker compose -p suppzone-existing run --rm odoo odoo --database=ubuntu --update=app_one --stop-after-init
docker compose -p suppzone-existing up -d odoo
```

## Logs and stopping

Follow Odoo logs:

```sh
docker compose logs -f odoo
```

Follow PostgreSQL logs:

```sh
docker compose logs -f db
```

Stop the default project while preserving both named volumes:

```sh
docker compose stop
```

For the restored project, use `docker compose -p suppzone-existing stop`. Do not add `-v` to `docker compose down` if you want to retain database or filestore data.
