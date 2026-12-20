#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/samsung/universal2100-common',
    'hardware/samsung_slsi-linaro/exynos',
    'hardware/samsung_slsi-linaro/graphics',
    'vendor/samsung/universal2100-common',
]

blob_fixups: blob_fixups_user_type = {
    'vendor/lib64/libexynoscamera3.so': blob_fixup()
        # NOP SecCameraIPCtoRIL::enable m_sendRequest()
        .sig_replace('14 00 00 94 0A 00 00 14', '1F 20 03 D5 0A 00 00 14')
        # NOP SecCameraIPCtoRIL::disable m_sendRequest()
        .sig_replace('A8 FF FF 97 0A 00 00 14', '1F 20 03 D5 0A 00 00 14')
        # Force RAW available on all cameras
        .sig_replace(
            '28 45 97 52 00 68 68 38 C0 03 5F D6',
            '20 00 80 52 1F 20 03 D5 C0 03 5F D6'
        )
        # Pet Detector is absent from the shipped vendor image. Keep the
        # configuration mode disabled so its preview plugin is never scheduled.
        .sig_replace(
            '34 00 80 52 05 00 00 14 F4 03 1F 2A 03 00 00 14',
            'F4 03 1F 2A'
        )
        .add_needed('libshim_camera.so'),
    'vendor/lib64/libtriplepreview_interface.so': blob_fixup()
        # Open the telephoto sensor only from 10x (instead of 1.5x) in the SAT
        # camera open ranges {ultrawide, wide, telephoto}. RAW captures from the
        # telephoto sensor make the ISP firmware reset the device, so the logical
        # camera stays on the wide sensor up to its 9.9x limit.
        .sig_replace(
            '00 00 00 3F 0A D7 1F 41 00 00 C0 3F 00 00 F0 41',
            '00 00 00 3F 0A D7 1F 41 00 00 20 41 00 00 F0 41'
        )
        # Start the fallback range, in which the wide and telephoto sensors
        # are kept open together, at 10x instead of 3x. Below 10x video
        # recording otherwise streams both sensors and drops frames to keep
        # them in sync.
        .sig_replace(
            '22 01 27 1E 43 01 27 1E 08 08 A8 52 63 0C 22 1E',
            '22 01 27 1E 43 01 27 1E 08 24 A8 52 63 0C 22 1E'
        ),
    'vendor/lib64/libvdis_core.so': blob_fixup()
        .add_needed('libsensorndkbridge_shim.so')
        .add_needed('libutils-v32.so'),
    (
        'vendor/lib/sensors.sensorhub.so',
        'vendor/lib64/sensors.sensorhub.so',
    ): blob_fixup()
        .add_needed('libutils-v32.so')
        .remove_needed('libhidltransport.so')
        .binary_regex_replace(b'_ZN7android6Thread3runEPKcim', b'_ZN7utils326Thread3runEPKcim'),
   (
       'vendor/lib/libaudioproxy2.so',
       'vendor/lib64/libaudioproxy2.so',
   ): blob_fixup()
        .remove_needed('libhwbinder.so')
        .replace_needed('libaudioroute.so', 'libaudioroute_exynos2100.so')
        .replace_needed('libtinyalsa.so', 'libtinyalsa_exynos2100.so'),
    'vendor/lib/hw/audio.primary.exynos2100.so': blob_fixup()
        .replace_needed('libaudioroute.so', 'libaudioroute_exynos2100.so'),
} # fmt: skip

module = ExtractUtilsModule(
    'o1s',
    'samsung',
    namespace_imports=namespace_imports,
    blob_fixups=blob_fixups,
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'universal2100-common', module.vendor
    )
    utils.run()
