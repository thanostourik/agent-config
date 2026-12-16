import type { ExpoConfig } from 'expo/config';

import release from './mobile-release.json';

const projectId = '<EAS project ID>';

const variants = {
  development: { name: 'Example Dev', identifier: 'com.example.app.dev', scheme: 'example-dev' },
  preview: { name: 'Example Preview', identifier: 'com.example.app.preview', scheme: 'example-preview' },
  production: { name: 'Example', identifier: 'com.example.app', scheme: 'example' },
};

const variantName = process.env.APP_VARIANT ?? 'development';
if (!(variantName in variants)) throw new Error(`Unknown APP_VARIANT: ${variantName}`);
const variant = variants[variantName as keyof typeof variants];

const config: ExpoConfig = {
  name: variant.name,
  slug: 'example',
  scheme: variant.scheme,
  version: release.version,
  updates: { url: `https://u.expo.dev/${projectId}` },
  extra: { eas: { projectId } },
  android: {
    package: variant.identifier,
    runtimeVersion: release.runtimeVersion.android,
  },
  ios: {
    bundleIdentifier: variant.identifier,
    runtimeVersion: release.runtimeVersion.ios,
  },
};

export default config;
