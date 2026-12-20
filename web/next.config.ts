import type { NextConfig } from "next";
import { createRequire } from "module";

if (process.platform === "win32") {
  const require = createRequire(import.meta.url);
  require("./scripts/win-exfat-fix.cjs");
}

const nextConfig: NextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
};

export default nextConfig;
