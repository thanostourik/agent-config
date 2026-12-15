import { execFileSync, spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const script = resolve(
  process.argv[2] ?? fileURLToPath(new URL('../assets/mobile-release.mjs', import.meta.url)),
);
const workspace = mkdtempSync(join(tmpdir(), 'mobile-release-'));
const bin = join(workspace, 'bin');
const problems = [];

const fakeCommand = `#!${process.execPath}
const { readFileSync, writeFileSync } = require('node:fs');
const { basename } = require('node:path');
const stateFile = process.env.FAKE_STATE;
const state = JSON.parse(readFileSync(stateFile, 'utf8'));
const args = process.argv.slice(2);
const flag = (name) => args[args.indexOf(name) + 1];
const reply = (value) => console.log(JSON.stringify(value));
const platforms = () => (flag('--platform') === 'all' ? ['android', 'ios'] : [flag('--platform')]);
const readRuntime = () => JSON.parse(readFileSync('mobile-release.json', 'utf8')).runtimeVersion;

const eas = {
  config: () =>
    reply({
      buildProfile: {
        channel: flag('--profile') + '-channel',
        environment: flag('--profile') + '-environment',
        env: { APP_VARIANT: flag('--profile') },
      },
      appConfig: { version: JSON.parse(readFileSync('mobile-release.json', 'utf8')).version },
    }),
  'fingerprint:generate': () =>
    reply({ hash: [process.env.APP_VARIANT, flag('--platform'), state.native].join('-') }),
  'build:list': () =>
    reply(
      state.builds.filter(
        (build) => build.platform.toLowerCase() === flag('--platform') && build.buildProfile === flag('--build-profile'),
      ),
    ),
  build: () => {
    const runtime = readRuntime();
    const builds = platforms().map((platform) => ({
      id: 'build-' + (state.builds.length + 1) + '-' + platform,
      platform: platform.toUpperCase(),
      status: state.failBuild === platform ? state.failStatus : 'FINISHED',
      buildProfile: flag('--profile'),
      runtime: { version: runtime[platform] },
      app: { slug: 'example', ownerAccount: { name: 'owner' } },
      artifacts: { applicationArchiveUrl: 'https://example.com/install.apk' },
    }));
    state.builds.unshift(...builds);
    reply(builds);
    if (builds.some(({ status }) => status === 'ERRORED')) process.exitCode = 1;
  },
  update: () => {
    const runtime = readRuntime();
    const updates = platforms().map((platform) => ({
      group: 'group-' + (state.updates.length + 1),
      platform,
      runtimeVersion: runtime[platform],
    }));
    state.updates.push({
      channel: flag('--channel'),
      environment: flag('--environment'),
      variant: process.env.APP_VARIANT,
    });
    reply(updates);
  },
};

const gh = {
  api: () => state.releases.forEach(({ tag, body }) => reply({ tag, body })),
  release: () => {
    if (state.failGitHub) process.exit(1);
    const [, action, tag] = args;
    const notes = readFileSync(0, 'utf8');
    if (action === 'create') {
      state.releases.push({ tag, body: notes + '\\n\\nGenerated notes', prerelease: args.includes('--prerelease') });
      require('node:child_process').execFileSync('git', ['tag', tag, flag('--target')]);
    } else {
      const release = state.releases.find((candidate) => candidate.tag === tag);
      release.body = notes;
      release.prerelease = false;
    }
  },
};

if (process.env.GH_TOKEN && basename(process.argv[1]) === 'eas') {
  console.error('eas received GH_TOKEN');
  process.exit(1);
}
({ eas, gh })[basename(process.argv[1])][args[0]]();
writeFileSync(stateFile, JSON.stringify(state));
`;

function createProject(name, { version = '0.0.0', runtimeVersion = { android: '0', ios: '0' }, builds = [] } = {}) {
  const dir = join(workspace, name);
  const stateFile = join(workspace, `${name}.json`);
  mkdirSync(dir);
  writeFileSync(join(dir, 'mobile-release.json'), JSON.stringify({ version, runtimeVersion }));
  writeFileSync(stateFile, JSON.stringify({ native: 'a', builds, updates: [], releases: [] }));
  const git = (...args) =>
    execFileSync('git', ['-c', 'user.name=example', '-c', 'user.email=example@example.com', ...args], {
      cwd: dir,
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    }).trim();
  git('init', '--initial-branch=main');
  git('add', '.');
  git('commit', '--no-gpg-sign', '--message', 'first');

  const readState = () => JSON.parse(readFileSync(stateFile, 'utf8'));
  return {
    git,
    readState,
    set: (changes) => writeFileSync(stateFile, JSON.stringify({ ...readState(), ...changes })),
    commit: () => git('commit', '--no-gpg-sign', '--allow-empty', '--message', 'change'),
    run(command, inputs) {
      const result = spawnSync(process.execPath, [script, command], {
        cwd: dir,
        encoding: 'utf8',
        env: {
          PATH: bin + delimiter + process.env.PATH,
          FAKE_STATE: stateFile,
          GH_TOKEN: 'fake',
          GITHUB_REPOSITORY: 'owner/example',
          BUMP: 'patch',
          DELIVERY: 'auto',
          CHANNEL: 'preview',
          PLATFORM: 'android',
          ...inputs,
        },
      });
      git('checkout', '--', 'mobile-release.json');
      return { ok: result.status === 0, output: result.stdout + result.stderr };
    },
    promote(tag, inputs) {
      git('checkout', '--detach', `refs/tags/${tag}`);
      const result = this.run('promote', { TAG: tag, ...inputs });
      git('checkout', 'main');
      return result;
    },
  };
}

function expectOutcome(name, { ok, output }, expected) {
  const passed = expected.every((text) => output.includes(text)) && ok === !expected.includes('Error:');
  console.log(`${passed ? 'ok  ' : 'FAIL'} ${name}`);
  if (!passed) problems.push(`${name}\nexpected: ${expected.join(' | ')}\n${output}`);
}

function expectEqual(name, actual, expected) {
  const passed = JSON.stringify(actual) === JSON.stringify(expected);
  console.log(`${passed ? 'ok  ' : 'FAIL'} ${name}`);
  if (!passed) problems.push(`${name}\nexpected: ${JSON.stringify(expected)}\nactual: ${JSON.stringify(actual)}`);
}

try {
  mkdirSync(bin);
  for (const command of ['eas', 'gh']) {
    writeFileSync(join(bin, command), fakeCommand);
    chmodSync(join(bin, command), 0o755);
  }

  const app = createProject('app');
  expectOutcome('the first release builds', app.run('release'), ['v0.0.1 preview android: build, runtime 1']);
  expectOutcome('unchanged native code gets an update', app.run('release', { BUMP: 'minor' }), [
    'v0.1.0 preview android: update, runtime 1',
  ]);
  expectEqual('an update uses the channel, environment and variables of its profile', app.readState().updates[0], {
    channel: 'preview-channel',
    environment: 'preview-environment',
    variant: 'preview',
  });
  expectOutcome('each platform has its own runtime', app.run('release', { PLATFORM: 'both' }), [
    'v0.1.1 preview android: update, runtime 1',
    'v0.1.1 preview ios: build, runtime 1',
  ]);
  app.set({ native: 'b' });
  expectOutcome('changed native code gets a build', app.run('release', { BUMP: 'major' }), [
    'v1.0.0 preview android: build, runtime 2',
  ]);

  expectOutcome('a malformed tag is refused', app.run('check-promotion', { TAG: 'v1.0.0; true' }), [
    'Error:', 'TAG must look like',
  ]);
  expectOutcome('an unknown tag is refused', app.run('check-promotion', { TAG: 'v9.9.9' }), [
    'Error:', 'is not a preview release',
  ]);
  expectOutcome('a preview tag passes the check', app.run('check-promotion', { TAG: 'v1.0.0' }), ['can be promoted']);
  expectOutcome('the first promotion builds on the tested runtime', app.promote('v1.0.0'), [
    'v1.0.0 production android: build, runtime 2',
  ]);
  const promoted = app.readState().releases.find(({ tag }) => tag === 'v1.0.0');
  expectEqual(
    'promotion keeps the preview result and the generated notes',
    ['| preview | Android |', '| production | Android |', 'Generated notes'].map((text) => promoted.body.includes(text)),
    [true, true, true],
  );
  expectEqual('promotion clears the prerelease flag', promoted.prerelease, false);
  expectOutcome('a second promotion is refused', app.run('check-promotion', { TAG: 'v1.0.0' }), [
    'Error:', 'is already in production',
  ]);
  expectOutcome('production cannot go back to an older tag', app.run('check-promotion', { TAG: 'v0.1.1' }), [
    'Error:', 'Production already has v1.0.0',
  ]);
  app.run('release');
  expectOutcome('a later promotion sends an update', app.promote('v1.0.1'), [
    'v1.0.1 production android: update, runtime 2',
  ]);
  app.run('release', { DELIVERY: 'runtime' });
  expectOutcome('a forced preview build also builds on promotion', app.promote('v1.0.2'), [
    'v1.0.2 production android: build, runtime 3',
  ]);

  const failures = createProject('failures');
  failures.run('release', { PLATFORM: 'both' });
  for (const failStatus of ['ERRORED', 'CANCELED']) {
    failures.set({ failBuild: 'ios', failStatus });
    const result = failures.run('release', { PLATFORM: 'both', DELIVERY: 'runtime' });
    expectOutcome(`a build that ends as ${failStatus} fails the run`, result, ['Error:']);
    expectEqual('the log has no download link', result.output.includes('install.apk'), false);
  }
  failures.set({ failBuild: null });
  expectEqual('a failed run records no release', failures.readState().releases.length, 1);
  expectOutcome('the next update still targets the last released build', failures.run('release', { PLATFORM: 'both' }), [
    'v0.0.2 preview android: update, runtime 1',
    'v0.0.2 preview ios: update, runtime 1',
  ]);
  failures.set({ native: 'b' });
  expectOutcome('a build never reuses the runtime of an unreleased build', failures.run('release'), [
    'v0.0.3 preview android: build, runtime 4',
  ]);
  failures.set({ failGitHub: true });
  expectOutcome('a GitHub failure fails the promotion', failures.promote('v0.0.3'), ['Error:']);
  failures.set({ failGitHub: false });
  expectOutcome('a failed promotion can be repeated', failures.promote('v0.0.3'), [
    'v0.0.3 production android: build, runtime 5',
  ]);

  const existing = createProject('existing', {
    version: '1.4.2',
    runtimeVersion: { android: '7', ios: '0' },
    builds: [
      { id: 'old', platform: 'IOS', status: 'FINISHED', buildProfile: 'production', runtime: { version: '3' } },
      { id: 'older', platform: 'IOS', status: 'FINISHED', buildProfile: 'production', runtime: { version: '1.0.0' } },
    ],
  });
  expectOutcome('an existing app keeps its version and runtime sequences', existing.run('release', { PLATFORM: 'both' }), [
    'v1.4.3 preview android: build, runtime 8',
    'v1.4.3 preview ios: build, runtime 4',
  ]);
  const oldCommit = existing.git('rev-parse', 'HEAD');
  existing.commit();
  existing.run('release');
  existing.git('checkout', '--detach', oldCommit);
  expectOutcome('a rerun on an older commit is refused', existing.run('release'), [
    'Error:', "v1.4.4 is not part of this commit's history",
  ]);
} finally {
  rmSync(workspace, { recursive: true, force: true });
}

if (problems.length > 0) {
  console.error(`\n${problems.join('\n\n')}`);
  process.exit(1);
}
