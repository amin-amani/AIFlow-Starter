"""Canonical identities and rendered agent instructions."""
import re
import subprocess as sp


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


class Contract:
    def __init__(self, prefix, digits):
        self.prefix, self.digits = prefix, digits
        self.example = prefix + '-' + str(16).zfill(digits)
        self.numeric = rf'{prefix}-[0-9]{{{digits},}}'

    def instructions(self):
        return (f'Task ID: {self.prefix}-<at least {self.digits} ASCII digits>, e.g. {self.example}. '
                'Put phases in titles/slugs only; keep one exact ID across ledger, handoff and manifest.\n'
                f'Branch: <type>/{self.example.lower()}-<lowercase-hyphen-slug>, e.g. '
                f'feature/{self.example.lower()}-delivery-diagnostics. Distinguish base, actual checkout and proposal.\n'
                'Set exactly Review or Blocked; put explanations on separate lines. '
                'Use preflight on the final four-member ZIP at the clean pinned base. Never generate a bundle.\n')

    def task(self, task):
        require(isinstance(task, str) and re.fullmatch(self.numeric, task),
                'Invalid task; expected ' + self.example + ' style (numeric ID only; move phase to title/slug, confirm identity)')

    def branches(self, meta, task):
        if 'base_branch' in meta:
            base = meta['base_branch']
            require(isinstance(base, str) and base and len(base) <= 255 and base.isprintable()
                    and base != 'HEAD' and not base.startswith(('-', 'refs/'))
                    and sp.run(['git', 'check-ref-format', 'refs/heads/' + base],
                               stdout=sp.DEVNULL, stderr=sp.DEVNULL).returncode == 0,
                    'Invalid base_branch; use the verified short branch name, e.g. main')
        if 'recommended_branch' in meta:
            name = meta['recommended_branch']
            pattern = rf'[a-z][a-z0-9]*/{task.lower()}-[a-z0-9]+(?:-[a-z0-9]+)*'
            example = 'feature/' + task.lower() + '-delivery-diagnostics'
            require(isinstance(name, str) and len(name) <= 255 and re.fullmatch(pattern, name),
                    'Invalid recommended_branch; use exact task with a lowercase slug, e.g. ' + example)
            require(name != meta.get('base_branch'), 'Recommended branch equals base; choose a distinct proposal')

    def ledger(self, text, task):
        sections = re.split(r'(?m)^ {0,3}##[ \t]+', text)[1:]
        candidates = [section for section in sections if re.match(re.escape(task) + r'(?![0-9])', section)]
        require(len(candidates) == 1, 'Expected one canonical ledger heading; consolidate duplicate/phase headings (phases use ###)')
        title, _, body = candidates[0].partition('\n')
        require(re.fullmatch(re.escape(task) + r'(?:[ \t]+\S.*)?', title.rstrip()),
                'Invalid ledger heading; put the phase after the numeric ID in the title')
        statuses = re.findall(r'(?m)^\s*(?:- )?Status:[ \t]*(.*)$', re.split(r'(?m)^ {0,3}#{3,} ', body)[0])
        require(statuses in (['Review'], ['Blocked']),
                'Expected exactly one Status: Review or Status: Blocked; move annotations to a separate line')
        return statuses[0]

    def handoff(self, text, task, status):
        identity = re.findall(r'(?m)^(?:- )?Task: (.*)$', text)
        states = re.findall(r'(?m)^(?:- )?Status: (.*)$', text)
        require(identity == [task] and states == [status],
                'Handoff must contain one exact Task: <manifest ID> and matching Status: Review or Blocked')
