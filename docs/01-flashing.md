# 1. Flashing BlackhatOS v1.6 on macOS

## Where the image is

The main repo `o7-machinehum/flipper-blackhat` had no usable release assets when I set this up.
The images are published in the separate OS repo:

```
https://github.com/o7-machinehum/flipper-blackhat-os/releases/download/armbian/v1.6/blackhat-os-armbian-v1_6.zip
```

## Verify before flashing

```bash
unzip -tq blackhat-os-armbian-v1_6.zip      # "No errors detected"
unzip -l  blackhat-os-armbian-v1_6.zip      # one file, 3879731200 bytes
unzip -o  blackhat-os-armbian-v1_6.zip
stat -f%z Armbian-unofficial_26.11.0-trunk_Flipper-blackhat_kali-rolling_edge_7.1.13.img   # 3879731200
```

The zip is about 1.1 GB, the image 3.6 GB.

## Find the right disk

```bash
diskutil list external physical
diskutil info disk4 | grep -iE "Media Name|Removable|Disk Size"
```

Check `Removable Media: Removable` and the size (here 127.9 GB) before writing. Picking the wrong
`diskN` overwrites that disk.

## Write

```bash
diskutil unmountDisk /dev/disk4
sudo dd if=Armbian-unofficial_26.11.0-trunk_Flipper-blackhat_kali-rolling_edge_7.1.13.img \
        of=/dev/rdisk4 bs=4m
sync
```

Press Ctrl-T while `dd` runs to see progress. `/dev/rdiskN` (raw device) is much faster than
`/dev/diskN` on macOS. I got about 80 MB/s, with `925+0 records in / 925+0 records out` and
3879731200 bytes written.

## Expected result

```
/dev/disk4 (external, physical):
   #:                       TYPE NAME                    SIZE       IDENTIFIER
   0:     FDisk_partition_scheme                        *127.9 GB   disk4
   1:                       0xEA                         268.4 MB   disk4s1
   2:                      Linux                         3.6 GB     disk4s2
                    (free space)                         124.0 GB   -
```

Then `diskutil eject /dev/disk4`.

## SD cards

The board's developer recommends the SanDisk Extreme. SanDisk Ultra cards are reported to be
unreliable, and Lexar or no-name cards are reported not to work at all. The Extreme 128 GB worked
for me on the first try.
