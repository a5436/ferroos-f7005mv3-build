# SPDX-License-Identifier: BSD-3-Clause
include $(TOPDIR)/rules.mk

PKG_NAME:=ferro-tailscale
PKG_VERSION:=1.106.7
PKG_RELEASE:=1
PKG_LICENSE:=BSD-3-Clause
PKG_FILE_DEPENDS:=$(CURDIR)/files

include $(INCLUDE_DIR)/package.mk
RSTRIP:=:

define Package/ferro-tailscale
  SECTION:=net
  CATEGORY:=Network
  SUBMENU:=VPN
  TITLE:=Tailscale for FerroOS (F7005MV3)
  URL:=https://github.com/GuNanOvO/openwrt-tailscale
  DEPENDS:=+ca-bundle +kmod-npu-tun
  PROVIDES:=tailscale
endef

define Package/ferro-tailscale/conffiles
/etc/config/tailscale
/etc/tailscale/
endef

define Build/Compile
endef

define Package/ferro-tailscale/install
	$(INSTALL_DIR) $(1)/usr/sbin $(1)/etc/init.d $(1)/etc/config $(1)/etc/uci-defaults
	$(INSTALL_BIN) ./files/tailscaled $(1)/usr/sbin/
	$(LN) tailscaled $(1)/usr/sbin/tailscale
	$(INSTALL_BIN) ./files/tailscale.init $(1)/etc/init.d/tailscale
	$(INSTALL_DATA) ./files/tailscale.conf $(1)/etc/config/tailscale
	$(INSTALL_BIN) ./files/05-tailscale-firstboot $(1)/etc/uci-defaults/05-tailscale-firstboot
endef

$(eval $(call BuildPackage,ferro-tailscale))
