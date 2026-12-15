import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';

const usage = 'Usage: node check-app-config.mjs <app folder> [preview profile] [production profile]';
const [appArgument, previewName = 'preview', productionName = 'production'] = process.argv.slice(2);
if (!appArgument) throw new Error(usage);

const appDir = resolve(appArgument);
const releaseFile = join(appDir, 'mobile-release.json');
const original = readFileSync(releaseFile, 'utf8');
const { build: buildProfiles, cli } = JSON.parse(readFileSync(join(appDir, 'eas.json'), 'utf8'));
const requireFromApp = createRequire(join(appDir, 'package.json'));
const expoCli = join(dirname(requireFromApp.resolve('expo/package.json')), 'bin/cli');
const { createFingerprintAsync } = requireFromApp('expo/fingerprint');
const platforms = ['android', 'ios'];
const problems = [];

function expect(condition, message) {
  if (!condition) problems.push(message);
}

function readProfile(name) {
  const profile = buildProfiles[name];
  if (!profile) throw new Error(`eas.json has no ${name} profile.`);
  const base = profile.extends ? readProfile(profile.extends) : {};
  return { ...base, ...profile, env: { ...base.env, ...profile.env } };
}

function readConfig(env) {
  const output = execFileSync('node', [expoCli, 'config', '--json'], {
    cwd: appDir,
    encoding: 'utf8',
    env: { ...process.env, ...env, EXPO_NO_DOTENV: '1' },
  });
  return JSON.parse(output);
}

async function fingerprint(platform, env) {
  const previousEnv = { ...process.env };
  Object.assign(process.env, env, { EXPO_NO_DOTENV: '1' });
  const result = await createFingerprintAsync(appDir, { platforms: [platform], silent: true });
  process.env = previousEnv;
  return result;
}

async function check(name) {
  const profile = readProfile(name);
  expect(profile.distribution === 'internal', `${name}: distribution is not internal`);
  expect(profile.channel, `${name}: no channel`);
  expect(profile.environment, `${name}: no environment`);
  expect(profile.autoIncrement === true, `${name}: autoIncrement is not true`);

  const before = {};
  for (const platform of platforms) before[platform] = await fingerprint(platform, profile.env);

  writeFileSync(
    releaseFile,
    JSON.stringify({ version: '98.7.6', runtimeVersion: { android: '123', ios: '456' } }),
  );
  const config = readConfig(profile.env);
  expect(config.version === '98.7.6', `${name}: version does not come from mobile-release.json`);
  expect(config.android?.runtimeVersion === '123', `${name}: android.runtimeVersion does not come from mobile-release.json`);
  expect(config.ios?.runtimeVersion === '456', `${name}: ios.runtimeVersion does not come from mobile-release.json`);
  expect(!config.ios?.version && !config.android?.version, `${name}: a platform version overrides the release version`);
  expect(config.updates?.url, `${name}: updates.url is missing`);
  expect(config.extra?.eas?.projectId, `${name}: extra.eas.projectId is missing`);

  for (const platform of platforms) {
    const after = await fingerprint(platform, profile.env);
    const changed = after.sources
      .filter((source) => !before[platform].sources.some(({ hash }) => hash === source.hash))
      .map((source) => source.filePath ?? source.id);
    expect(
      after.hash === before[platform].hash,
      `${name}: the ${platform} fingerprint changes with mobile-release.json (${changed.join(', ')})`,
    );
    console.log(`${name} ${platform}: fingerprint ${after.hash}`);
  }
  writeFileSync(releaseFile, original);

  console.log(
    `${name}: ${config.android?.package}, ${config.ios?.bundleIdentifier}, channel ${profile.channel}, environment ${profile.environment}`,
  );
  return { channel: profile.channel, package: config.android?.package, bundle: config.ios?.bundleIdentifier };
}

try {
  expect(cli?.appVersionSource === 'remote', 'eas.json: cli.appVersionSource is not remote');
  expect(!cli?.requireCommit, 'eas.json: cli.requireCommit blocks builds with a filled-in mobile-release.json');
  const preview = await check(previewName);
  const production = await check(productionName);
  expect(preview.channel !== production.channel, 'preview and production share a channel');
  if (preview.package === production.package || preview.bundle === production.bundle) {
    console.log('Note: preview and production share an app identifier, so a phone can hold only one of them.');
  }
} finally {
  writeFileSync(releaseFile, original);
}

if (problems.length > 0) {
  console.error(`\n${problems.join('\n')}`);
  process.exit(1);
}
console.log('\nThe app config is ready for mobile releases.');
