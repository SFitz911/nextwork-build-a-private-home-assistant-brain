# Source excerpts (copied verbatim)

From the canonical D9N29T device page: https://github.com/Gamer92000/echo-dot-assist/blob/main/devices/donut/README.md (fetched 2026-12-02).

### Requirements

Besides the general [requirements](../../README.md#requirements):

- An Echo Dot 3 from 2018 (D9N29T), **not** the 2019–2020 refresh (`crumpet`, C78MP8) or the one with the clock (`doebrite`, 36EBT3), and a way to reach its **hidden
  USB port**: see [USB access](#usb-access). This is the hard part.
- These files, not included (proprietary or third-party). The first two go into `firmware/donut/`, which is
  git-ignored, like everything below `firmware/`:

| File | Source | sha256 |
|---|---|---|
| `update-kindle-donut_puffin-NS65741_user_8138_0013222529668.bin` | stock Fire OS 6574.1 for `donut_puffin`, from [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.donut.android.os/f7cd5f3b6d6bfa59e5ba6a6779285c34-13222529668-fire-os-6574-1-ns65741-8138-2026-08-31/) | `ac22b78cf94c2ebacfa90447b770b803d9f72f35858d5218975d97fea95a0245` |
| `magiskpolicy32` | `lib/armeabi-v7a/libmagiskpolicy.so` of `Magisk-v30.7.apk`, [Magisk v30.7](https://github.com/topjohnwu/Magisk/releases/tag/v30.7) (APK `e0d32d2123532860f97123d927b1bb86c4e08e6fd8a48bfc6b5bee0afae9ebd5`); `scripts/setup.sh` fetches it itself | `e5fafc1fa9486950ce9ba476f5723754d260014515ced72b4560238e6c560f3a` |
| `toolchain/android-ndk-r21e/` | unpack <https://dl.google.com/android/repository/android-ndk-r21e-linux-x86_64.zip> into `toolchain/` | – |

The unlock's and the root's own files (`boot-root.zip`) are the [XDA thread][xda]'s: it says which, kept current with
its procedure. Nothing here downloads or reads them.

Use exactly this firmware version, also when the Echo already runs a newer one, and also where a guide or thread says
to update to the newest first: everything was worked out against its binaries, `scripts/setup.sh` only takes the file
with this checksum (another version renamed to its name does not pass, issue #62), and `scripts/probe.sh` checks the
Echo for it. Flashing it during the unlock replaces whatever the Echo ran before.

### USB access

The Echo Dot 3 has no USB socket; its USB data lines end on test pads on the main board. The case has to be opened and
a USB cable soldered to those pads. How to open the case: the guides linked under "Requirements" in the
[XDA thread][xda].

> [!TIP]
> **Community made 3D printable solderless options:**
>
> - Pogo pins: [Echo Dot 3 (donut) Pogo Pin Holder for TM3 / TM4 / TM5](https://www.printables.com/model/1904685-echo-dot-3-donut-pogo-pin-holder-for-tm3-tm4-tm5-s) (Printables), by [dosdroid](https://github.com/dosdroid)
> - Wires only: [Echo Dot 3 USB jig](https://makerworld.com/cs/models/3551062-echo-dot-3-usb-jig) (MakerWorld), by [gabrielebu](https://github.com/gabrielebu)
>
> Be careful with these: pressed-on contacts (the bare wires most of all) can lose contact and break off the unlock
> midway. The bootrom still answers afterwards, so reseat the contacts and run the unlock again.

| USB cable wire | Pad on the Echo's board |
|---|---|
| black (GND) | TM3, or any other ground (the metal shield/case works too) |
| white (D−) | TM4 |
| green (D+) | TM5 |
| red (VCC, 5 V) | **nothing**: leave it unconnected and insulate its end, so it cannot touch the board |

The Echo takes its power from its own adapter, not from USB.

Use a cable with a USB-A plug for the PC end. With a USB-C plug there (a cut USB-C to USB-C cable), the PC sees no
device: a USB-C port switches the connection on only once the plug's CC wire (often yellow) goes to ground through a
5.1 kΩ resistor, which sits in the device a cable normally leads to (forum, 2026-10-22). Add that resistor, or take a
USB-A cable, which needs none.

Keep the Echo unplugged (no power, no USB) until the thread's unlock says otherwise.
