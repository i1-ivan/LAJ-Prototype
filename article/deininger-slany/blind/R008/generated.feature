Feature: Depositing and maintaining datasets
  As a depositor, I want to deposit and maintain datasets through a simple web interface

  Background:
    Given I am a depositor

  Scenario: Deposit datasets through a simple web interface
    When I access the web interface
    Then I can deposit and maintain datasets without needing to install new software

  Scenario: Familiar user interface
    When I access the web interface
    Then the interface is familiar to me and consistent with other University systems

  Scenario: Deposit datasets through Pure
    When I access Pure
    Then I can deposit and maintain datasets as part of managing my research outputs

  Scenario: Deposit datasets through Virtual Research Environments and other workflow tools
    When I access a Virtual Research Environment or other workflow tool
    Then I can deposit and maintain datasets using tools I am familiar with

  Scenario: Deposit existing files
    Given I have files to deposit
    When I attempt to deposit the files
    Then I can deposit the files without needing to convert them to a different format
