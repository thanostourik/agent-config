import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, relative, resolve } from 'node:path';

const [appArgument] = process.argv.slice(2);
if (!appArgument) throw new Error('Usage: node check-app-config.mjs <app folder>');

const appDir = resolve(appArgument);
const releaseFile = join(appDir, 'mobile-release.json');
const { profiles, versionFiles } = JSON.parse(
  readFileSync(join(appDir, 'mobile-release.config.json'), 'utf8'),
);
const originals = new Map(
  [releaseFile, ...versionFiles.map((file) => join(appDir, file))].map((file) => [file, readFileSync(file, 'utf8')]),
);
const currentVersion = JSON.parse(originals.get(releaseFile)).version;
const { build: buildProfiles, cli } = JSON.parse(readFileSync(join(appDir, 'eas.json'), 'utf8'));
const requireFromApp = createRequire(join(appDir, 'package.json'));
const expoCli = join(dirname(requireFromApp.resolve('expo/package.json')), 'bin/cli');
const { createFingerprintAsync } = requireFromApp('expo/fingerprint');
const platforms = ['android', 'ios'];
const problems = [];

function expect(condition, message) {
  if (!condition) problems.push(message);
}

function fillIn(version, runtimeVersion) {
  for (const [file, text] of originals) {
    const runtimes = file === releaseFile ? { runtimeVersion } : {};
    writeFileSync(file, `${JSON.stringify({ ...JSON.parse(text), version, ...runtimes }, null, 2)}\n`);
  }
}

function restore() {
  for (const [file, text] of originals) writeFileSync(file, text);
}

function readProfile(name) {
  const profile = buildProfiles[name];
  if (!profile) throw new Error(`eas.json has no ${name} profile.`);
  const base = profile.extends ? readProfile(profile.extends) : {};
  return { ...base, ...profile, env: { ...base.env, ...profile.env } };
}

function appEnvironment(env) {
  const { PATH, HOME, TMPDIR } = process.env;
  return { PATH, HOME, ...(TMPDIR && { TMPDIR }), ...env, EXPO_NO_DOTENV: '1' };
}

function readConfig(env) {
  const output = execFileSync('node', [expoCli, 'config', '--json'], {
    cwd: appDir,
    encoding: 'utf8',
    env: appEnvironment(env),
  });
  return JSON.parse(output);
}

async function fingerprint(platform, env) {
  const previousEnv = process.env;
  process.env = appEnvironment(env);
  try {
    return await createFingerprintAsync(appDir, { platforms: [platform], silent: true });
  } finally {
    process.env = previousEnv;
  }
}

async function check(name) {
  const profile = readProfile(name);
  expect(profile.distribution === 'internal', `${name}: distribution is not internal`);
  expect(profile.channel, `${name}: no channel`);
  expect(profile.environment, `${name}: no environment`);
  expect(profile.autoIncrement === true, `${name}: autoIncrement is not true`);

  const before = {};
  for (const platform of platforms) before[platform] = await fingerprint(platform, profile.env);

  fillIn('98.7.6', { android: '123', ios: '456' });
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
      `${name}: the ${platform} fingerprint changes with the version files (${changed.join(', ')})`,
    );
    console.log(`${name} ${platform}: fingerprint ${after.hash}`);
  }
  restore();

  console.log(
    `${name}: ${config.android?.package}, ${config.ios?.bundleIdentifier}, channel ${profile.channel}, environment ${profile.environment}`,
  );
  return { channel: profile.channel, package: config.android?.package, bundle: config.ios?.bundleIdentifier };
}

try {
  for (const [file, text] of originals) {
    expect(
      JSON.parse(text).version === currentVersion,
      `${relative(appDir, file)}: version is ${JSON.parse(text).version}, but mobile-release.json has ${currentVersion}`,
    );
  }
  expect(cli?.appVersionSource === 'remote', 'eas.json: cli.appVersionSource is not remote');
  expect(!cli?.requireCommit, 'eas.json: cli.requireCommit blocks promotions, which set the production runtime in a temporary copy');
  const preview = await check(profiles.preview);
  const production = await check(profiles.production);
  expect(preview.channel !== production.channel, 'preview and production share a channel');
  if (preview.package === production.package || preview.bundle === production.bundle) {
    console.log('Note: preview and production share an app identifier, so a phone can hold only one of them.');
  }
} finally {
  restore();
}

if (problems.length > 0) {
  console.error(`\n${problems.join('\n')}`);
  process.exit(1);
}
console.log('\nThe app config is ready for mobile releases.');
