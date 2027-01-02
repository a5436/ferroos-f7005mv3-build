# SPDX-License-Identifier: GPL-2.0-only

define Device/zte_f7000mv3
  $(Device/zte-xgpon-onu-nand-ubi)
  DEVICE_VENDOR := ZTE
  DEVICE_MODEL := ZXHN F7000MV3
  DEVICE_DTS := zx279133-zte-f7000mv3
  DEVICE_DTS_CONFIG := config-1
  DEVICE_PACKAGES := kmod-zte-direct-ge ethtool i2c-tools
  SUPPORTED_DEVICES := zte,f7000mv3
  KERNEL_SIZE := 16384k
endef
TARGET_DEVICES += zte_f7000mv3
