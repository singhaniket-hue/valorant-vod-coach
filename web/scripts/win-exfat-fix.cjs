/**
 * Windows exFAT compatibility shim for Node.js fs.readlink.
 *
 * Windows's exfat.sys driver returns ERROR_DIRECTORY (mapped by libuv to EISDIR)
 * instead of EINVAL when readlink is called on a regular file or non-junction
 * directory. Webpack, enhanced-resolve, and @vercel/nft expect EINVAL for
 * non-symlinks. No-op on Linux/macOS (e.g. Vercel).
 */
if (process.platform === "win32") {
  const fs = require("fs");
  const path = require("path");

  const normalizeErr = (err) => {
    if (err && err.code === "EISDIR") {
      err.code = "EINVAL";
    }
    return err;
  };

  const origReadlink = fs.readlink;
  fs.readlink = function patchedReadlink(...args) {
    const cb = args[args.length - 1];
    if (typeof cb === "function") {
      args[args.length - 1] = function (err, linkString) {
        cb(normalizeErr(err), linkString);
      };
    }
    return origReadlink.apply(this, args);
  };

  const origReadlinkSync = fs.readlinkSync;
  fs.readlinkSync = function patchedReadlinkSync(...args) {
    try {
      return origReadlinkSync.apply(this, args);
    } catch (err) {
      throw normalizeErr(err);
    }
  };

  if (fs.promises && fs.promises.readlink) {
    const origPromisesReadlink = fs.promises.readlink;
    fs.promises.readlink = async function patchedPromisesReadlink(...args) {
      try {
        return await origPromisesReadlink.apply(this, args);
      } catch (err) {
        throw normalizeErr(err);
      }
    };
  }

  // Ensure Next.js child build workers on Windows also inherit the shim
  const selfPath = path.resolve(__filename).replace(/\\/g, "/");
  const reqFlag = `--require "${selfPath}"`;
  const currentOpts = process.env.NODE_OPTIONS || "";
  if (!currentOpts.includes(selfPath)) {
    process.env.NODE_OPTIONS = currentOpts ? `${currentOpts} ${reqFlag}` : reqFlag;
  }
}
