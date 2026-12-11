"""Actual local Git integration plus explicit synthetic release/agent fixtures."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def total(subtotal, threshold=6000, inclusive=True):
    if type(subtotal) is not int or subtotal < 0:
        raise ValueError('Nonnegative integer cents; booleans excluded')
    if subtotal == 0:
        return 0
    free = subtotal >= threshold if inclusive else subtotal > threshold
    return subtotal if free else subtotal + 500


def git_merge_trace():
    """No remote, user's repository or user Git configuration is accessed."""
    with tempfile.TemporaryDirectory(prefix='course-git-') as directory:
        root=Path(directory)
        env=dict(os.environ)
        env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_AUTHOR_NAME='Course fixture',GIT_AUTHOR_EMAIL='fixture@example.invalid',
                   GIT_COMMITTER_NAME='Course fixture',GIT_COMMITTER_EMAIL='fixture@example.invalid',
                   GIT_AUTHOR_DATE='2026-12-10T00:00:00+00:00',
                   GIT_COMMITTER_DATE='2026-12-10T00:00:00+00:00',
                   GIT_TERMINAL_PROMPT='0')
        def git(*args,check=True):
            return subprocess.run(['git','-c','core.hooksPath='+os.devnull,
                                   '-c','commit.gpgsign=false',*args],cwd=root,
                                  env=env,capture_output=True,text=True,check=check)
        def commit(message):
            git('add','config.json','guide.txt');git('commit','-m',message)
            return git('rev-parse','HEAD').stdout.strip()
        def config(threshold):
            (root/'config.json').write_text(json.dumps({'free_shipping':threshold,'shipping_fee':500},indent=2)+'\n')
        git('init','--initial-branch=main')
        config(5000);(root/'guide.txt').write_text('Free shipping from 5000 cents.\n')
        a=commit('A: selected base')
        git('branch','feature')
        config(6000);b=commit('B: main threshold')
        git('checkout','feature');config(4000)
        (root/'guide.txt').write_text('Free shipping from 4000 cents.\n')
        c=commit('C: feature threshold and guide')
        git('checkout','main')
        merging=git('merge','--no-ff','--no-commit','feature',check=False)
        assert merging.returncode==1
        conflicts=git('diff','--name-only','--diff-filter=U').stdout.splitlines()
        assert conflicts==['config.json']
        stale_guide='4000' in (root/'guide.txt').read_text()
        config(6000);(root/'guide.txt').write_text('Free shipping from 6000 cents.\n')
        commit('M: resolve accepted rule and guide')
        parents=git('show','-s','--format=%P','HEAD').stdout.strip().split()
        merged=json.loads((root/'config.json').read_text())
        return {'diverged':b!=c and a not in [b,c],
                'conflicts':conflicts,'clean_merge_left_stale_guide':stale_guide,
                'two_expected_parents':parents==[b,c],
                'threshold':merged['free_shipping'],
                'guide_consistent':str(merged['free_shipping']) in (root/'guide.txt').read_text()}


def canary_gate(failures, requests, allowed_failures=2, selected_requests=100):
    if not 0 <= failures <= requests or requests != selected_requests:
        raise ValueError('Use the predefined 100-request observation window')
    return failures <= allowed_failures


def compatible_release(digest, expected, config_version, expected_config,
                       schema, supported_schemas):
    return (digest==expected and config_version==expected_config
            and schema in supported_schemas)


def main():
    trace=git_merge_trace()
    print('117 actual Git:',json.dumps(trace,sort_keys=True))
    inputs=[5999,6000,6001]
    expected=[6499,6000,6001]
    print('118 independent expected:',expected)
    print('118 corrected:',[total(x) for x in inputs])
    print('118 strict-greater mutant:',[total(x,inclusive=False) for x in inputs])
    artifact_a=hashlib.sha256(b'synthetic artifact A').hexdigest()
    artifact_b=hashlib.sha256(b'synthetic artifact B').hexdigest()
    assert artifact_a!=artifact_b
    print('119 candidate identity and compatibility:',compatible_release(artifact_b,artifact_b,'C2','C2',1,{1}))
    print('119 canary:', '8/100 = 8%; gate <= 2%;',canary_gate(8,100))
    print('119 rollback selected tuple: A, C1, schema 1')
    print('119 mismatched configuration rejected:',not compatible_release(artifact_a,artifact_a,'C2','C1',1,{1}))
    print('119 incompatible schema rejected:',not compatible_release(artifact_a,artifact_a,'C1','C1',2,{1}))
    print('120 R0 boundary:',total(6000,inclusive=False),'expected',6000)
    print('120 R1 boundaries:',[total(x) for x in inputs])
    print('120 trace scope: deterministic fixture; no model or deployment run')


if __name__=='__main__':main()
