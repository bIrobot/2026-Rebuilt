import math

import commands2
import commands2.button
import wpimath
import wpilib
from wpilib import DriverStation, SmartDashboard

from commands2 import cmd

from constants import AutoConstants, DriveConstants, ModuleConstants, OIConstants
from subsystems.drivesubsystem import DriveSubsystem
from subsystems.Motors import Intake
from subsystems.TurretTurn import Turn
from subsystems.TurretShoot import Shooter


class RobotContainer:
    def __init__(self) -> None:
        self.robotDrive = DriveSubsystem()
        self.Motors = Intake()
        self.Shooter = Shooter()
        self.Aiming = Turn()

        self.driverController = commands2.button.CommandXboxController(
            OIConstants.kDriverControllerPort
        )

        self.configureButtonBindings()

        self.ticks = 0
        self.lasttx = 0
        self.seeking = False

        self.robotDrive.setDefaultCommand(
            commands2.RunCommand(
                lambda: self.robotDrive.drive(
                    -wpimath.applyDeadband(
                        self.driverController.getLeftY(), OIConstants.kDriveDeadband
                    ),
                    -wpimath.applyDeadband(
                        self.driverController.getLeftX(), OIConstants.kDriveDeadband
                    ),
                    -wpimath.applyDeadband(
                        self.driverController.getRightX(), OIConstants.kDriveDeadband
                    ),
                    False,
                    True,
                ),
                self.robotDrive,
            )
        )

    def configureButtonBindings(self) -> None:
        self.driverController.povUp().whileTrue(
            cmd.runEnd(
                lambda: self.Motors.startArm(0.3),
                lambda: self.Motors.stopArm(),
                self.Motors,
            )
        )

        self.driverController.povDown().whileTrue(
            cmd.runEnd(
                lambda: self.Motors.startArm(-0.3),
                lambda: self.Motors.stopArm(),
                self.Motors,
            )
        )

        self.driverController.rightTrigger().whileTrue(
            cmd.runEnd(
               lambda: self.Shooter.startShoot(1),
               lambda: self.Shooter.stopShoot(),
               self.Shooter,
            )
        )
        self.driverController.leftTrigger().whileTrue(
            cmd.runEnd(
                lambda:( 
                    self.Motors.startBed(.5),
                    self.Motors.startIndex(.5)
                ),
                lambda: (
                    self.Motors.stopBed(),
                    self.Motors.stopIndex()
                ),
                self.Motors,
            )
        )
        self.driverController.a().whileTrue(
            cmd.runEnd(
                lambda: self.Motors.startIntake(.7),
                lambda: self.Motors.stopIntake(),
                self.Motors,
            )
        )
        self.driverController.rightBumper().whileTrue(
            cmd.runEnd(
                lambda: self.Aiming.Turret.set(.05),
                lambda: self.Aiming.Turret.set(0),
                self.Aiming,
            )
        )
        self.driverController.leftBumper().whileTrue(
            cmd.runEnd(
                lambda: self.Aiming.Turret.set(-.05),
                lambda: self.Aiming.Turret.set(0),
                self.Aiming,
            )
        )