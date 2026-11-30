Feature: Retrieve GitHub repository metadata

  Background:
    Given the request Accept header is "application/vnd.github+json"
    And automatic redirect following is disabled

  Scenario: Retrieve an existing public repository without authentication
    Given a public repository "example-owner/example-repo" exists with ID 123
    And the request has no authentication token
    When I send a GET request to "/repos/example-owner/example-repo"
    Then the response status is 200
    And the response body is JSON
    And the response field "id" is 123
    And the response field "name" is "example-repo"
    And the response field "full_name" is "example-owner/example-repo"
    And the response field "owner.login" is "example-owner"

  Scenario: Retrieve the same repository with different path parameter casing
    Given a public repository "example-owner/example-repo" exists with ID 123
    When I send a GET request to "/repos/EXAMPLE-OWNER/Example-Repo"
    Then the response status is 200
    And the JSON response field "id" is 123

  Scenario: Request a permanently moved repository
    Given a repository has permanently moved from "example-owner/old-repo" to "example-owner/new-repo"
    When I send a GET request to "/repos/example-owner/old-repo"
    Then the response status is 301

  Scenario: Request a repository in a forbidden-access condition
    Given a controlled API test fixture has a forbidden-access condition for "example-owner/restricted-repo"
    When I send a GET request to "/repos/example-owner/restricted-repo"
    Then the response status is 403

  Scenario: Request a nonexistent repository
    Given no repository named "missing-repo" exists under "example-owner"
    When I send a GET request to "/repos/example-owner/missing-repo"
    Then the response status is 404
