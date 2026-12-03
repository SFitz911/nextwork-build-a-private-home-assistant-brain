# Echo Conversion Safety Brief

_The chat model's draft (`claude-chat-draft.md`), corrected line by line against the canonical device page (`source-excerpts.md`). No command was run, and no hardware was touched._

| Item | Value (from the device page) |
|---|---|
| Echo model | **D9N29T**: Echo Dot 3rd gen, 2018 (`donut`, MediaTek MT8516) |
| Required firmware | **Fire OS 6574.1** (`NS65741`), exactly this version, even if the Echo already runs something newer |
| Host requirement | A **Linux PC running Linux directly** (not macOS, not a VM or WSL; a live USB stick works), with `adb`, `fastboot`, `python3`, `make`, `unzip`, `debugfs`. The unlock needs direct USB. |
| USB access | No USB socket. USB data is on test pads under the case: TM4 = D−, TM5 = D+, TM3 (or shield) = GND. **The red 5 V wire stays unconnected and insulated.** The Echo is powered by its own adapter. |

## Read-only checks (these don't write anything to the Echo)
- Read the model number on the base: it must be **D9N29T**. Not C78MP8 (2019–2020 refresh) and not 36EBT3 (the clock model).
- Confirm which Mac is the follow-on host. The page needs a Linux PC with direct USB, so neither an Intel Mac nor an Apple silicon Mac qualifies as-is. Intel Mac: boot a Linux live USB on the bare machine. Apple silicon Mac: use a separate x86/ARM Linux PC; a VM won't do.
- Check the firmware file's sha256 against the page's table, using the file only, not the device.
- Look at the USB wiring table and the solderless jig options. Reading them changes nothing.

## Actions that can write to the Echo (out of scope for this project)
- The bootrom unlock (`kamakiri-donut`), flashing stock Fire OS 6574.1, TWRP, `boot-root`, and the system install (`install-system.sh`, which patches `/sepolicy` and writes the system partition).
- Setting the Echo up with the Alexa app or putting it on Wi-Fi, which can **auto-update** it past the exploitable firmware.

## Stop points (stop here instead of guessing)
1. The model number isn't exactly D9N29T, or you can't read it.
2. The firmware version isn't 6574.1, or the file's checksum doesn't match.
3. You'd have to do the unlock from macOS, a VM or WSL.
4. You're unsure which pad is which, or the 5 V wire could touch the board.
5. A pressed-on (solderless) contact slips during an unlock. Stop, reseat, and only re-run as the page describes.
6. Any step would be run from a script when the page says to do it by hand (unlock and boot-root).
7. Anything says "update first". The page says to use exactly 6574.1.

**Decision for this project:** stop before any write. The Echo stays untouched. A future conversion would be a separate project on a Linux PC.

## Corrections made to the draft (`claude-chat-draft.md`, local qwen2.5:3b)
- **Wrong:** it said `magiskpolicy32` goes in `lib/armeabi-v7a/`. The page puts it in `firmware/donut/`; `lib/armeabi-v7a/libmagiskpolicy.so` is only where it comes from inside the APK.
- **Misleading:** it presented a cut USB-C cable plus resistor and solderless jigs as the way in. The page prefers a USB-A cable (no resistor needed) and warns that pressed-on contacts can slip mid-unlock. I made that a stop point.
- **Missing:** it never separated read-only checks from write actions, which the prompt asked for, and it left out the Linux-PC-with-direct-USB host requirement (not macOS or a VM). Both added above.
- **Invented:** it described "removing screws and the protective cover". The page doesn't describe opening the case; it points to the XDA thread. Dropped.
- **Kept:** the model exclusions (C78MP8, 36EBT3), the exact firmware file, the TM3/TM4/TM5 pads, and the unconnected 5 V wire.
