"""
.. module: security_monkey.watchers.github.team
    :platform: Unix
    :synopsis: Watcher for GitHub Organization Teams.

.. version:: $$VERSION$$
.. moduleauthor:: Mike Grima <mgrima@netflix.com>

"""
from security_monkey import app
from security_monkey.common.github.util import get_github_creds, iter_org, strip_url_fields
from security_monkey.datastore import Account
from security_monkey.decorators import record_exception
from security_monkey.exceptions import InvalidResponseCodeFromGitHubError
from security_monkey.watcher import Watcher, ChangeItem
import requests

GITHUB_URL = "https://api.github.com/"


class GitHubTeam(Watcher):
    index = 'team'
    i_am_singular = 'team'
    i_am_plural = 'teams'
    account_type = 'GitHub'

    def __init__(self, accounts=None, debug=False):
        super().__init__(accounts=accounts, debug=debug)
        self.honor_ephemerals = True
        self.ephemeral_paths = []
        self.github_creds = get_github_creds(self.accounts)

    def slurp(self):
        @record_exception(source=f"{self.index}-watcher")
        def fetch_org_teams(account_name, exception_map):
            account = Account.query.filter_by(name=account_name).first()

            app.logger.debug(f"Fetching organization teams for: {account.identifier}")
            teams = strip_url_fields(self.list_org_teams(account.identifier))

            item_list = [
                GitHubTeamItem(
                    account=account.name,
                    name=team["name"],
                    arn=f"{account.identifier}/team/{team['slug']}",
                    config=team,
                    source_watcher=self
                )
                for team in teams
            ]

            return item_list, exception_map

        @iter_org(orgs=self.accounts)
        def slurp_items(account_name, exception_map):
            if self.check_ignore_list(account_name):
                app.logger.debug(f"Skipping ignored account: {account_name}")
                return [], exception_map

            return fetch_org_teams(account_name, exception_map)

        return slurp_items(index=self.index)

    def list_org_teams(self, org):
        headers = {
            'Authorization': f'token {self.github_creds[org]}'
        }

        params = {"page": 1}
        teams = []

        while True:
            url = f"{GITHUB_URL}orgs/{org}/teams"
            result = requests.get(url, headers=headers, params=params)

            if result.status_code != 200:
                raise InvalidResponseCodeFromGitHubError(org, result.status_code)

            teams.extend(result.json())

            if not result.links.get("last"):
                break

            params["page"] += 1

        return teams


class GitHubTeamItem(ChangeItem):
    def __init__(self, account=None, name=None, arn=None, config=None, source_watcher=None):
        super().__init__(index=GitHubTeam.index,
                         region="universal",
                         account=account,
                         name=name,
                         arn=arn,
                         new_config=config or {},
                         source_watcher=source_watcher)
