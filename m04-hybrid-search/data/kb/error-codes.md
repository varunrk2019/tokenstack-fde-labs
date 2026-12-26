# Error code catalogue

## SC-1042 certificate expired
SecureConnect shows SC-1042 when the device certificate has expired. Open the Self-Service portal and run "Renew device certificate", then restart the client.

## SC-1024 certificate not found
SecureConnect shows SC-1024 when no device certificate is installed at all, usually on a freshly reimaged laptop. Raise a ticket with the IT desk; they push a new certificate within 4 hours.

## SC-2201 gateway timeout
SecureConnect shows SC-2201 when the VPN gateway does not answer within 30 seconds. Switch to the backup gateway "Mumbai-2" in the client settings.

## SC-2210 gateway rejected the session
SecureConnect shows SC-2210 when the gateway rejects the session because another device is already connected with the same account. Disconnect the other device first; only one VPN session per person is allowed.

## MDM-77 device not compliant
The device management agent shows MDM-77 when disk encryption is turned off. Turn on FileVault on macOS or BitLocker on Windows, then wait 15 minutes for the compliance check to rerun.

## MDM-71 operating system too old
The device management agent shows MDM-71 when the operating system is more than two major versions behind. Update the operating system; access to email is blocked until you do.

## PRN-503 print queue full
Printers show PRN-503 when the floor print queue has more than 200 waiting jobs. Wait 10 minutes or send the job to the printer on the next floor.

## MAIL-552 mailbox full
Outgoing email bounces with MAIL-552 when your mailbox is over the 50 GB quota. Archive old mail with the "Online archive" button; it frees space within an hour.
