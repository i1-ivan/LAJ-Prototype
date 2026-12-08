Feature: Employment Services Centre

  Scenario: Jobseeker registers and uploads a curriculum vitae
    Given an unregistered jobseeker
    When the jobseeker registers with declared skills:
      | skill |
      | Java  |
      | SQL   |
    And the jobseeker uploads curriculum vitae "cv.pdf"
    Then the jobseeker is registered
    And curriculum vitae "cv.pdf" is associated with the jobseeker

  Scenario: Employer posts a vacancy with required skills
    Given a registered employer
    When the employer posts a vacancy "Software Developer" with required skills:
      | skill |
      | Java  |
      | SQL   |
    Then the vacancy "Software Developer" is available
    And the vacancy has the required skills:
      | skill |
      | Java  |
      | SQL   |

  Scenario: Jobseeker is matched to a vacancy based on declared skills
    Given a registered jobseeker with declared skills:
      | skill |
      | Java  |
      | SQL   |
    And a vacancy "Software Developer" with required skills:
      | skill |
      | Java  |
      | SQL   |
    When vacancy matching is performed
    Then the jobseeker is matched to the vacancy "Software Developer"

  Scenario: Jobseeker applies to a matched vacancy
    Given a registered jobseeker
    And the jobseeker is matched to the vacancy "Software Developer"
    When the jobseeker applies to the matched vacancy "Software Developer"
    Then an application from the jobseeker exists for the vacancy "Software Developer"

  Scenario: Employer is notified when a new application is received
    Given a registered employer posted the vacancy "Software Developer"
    And a registered jobseeker is matched to the vacancy "Software Developer"
    When the jobseeker applies to the matched vacancy "Software Developer"
    Then the employer is notified that a new application was received for the vacancy "Software Developer"
