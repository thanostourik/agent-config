/** @type {import('expo/fingerprint').Config} */
module.exports = {
  ignorePaths: ['mobile-release.json'],
  sourceSkips: [
    'ExpoConfigVersions',
    'ExpoConfigRuntimeVersionIfString',
    'PackageJsonAndroidAndIosScriptsIfNotContainRun',
    'EasJson',
    'Easignore',
    'AutolinkingConfigPaths',
  ],
};
