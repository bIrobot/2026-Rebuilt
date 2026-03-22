import rev
import commands2
from constants import DriveConstants


class Intake(commands2.Subsystem):
    def __init__(self):
        super().__init__()
        self.setName("Intake")
	
        self.Bed = rev.SparkMax(
            DriveConstants.Bedrollers, rev.SparkLowLevel.MotorType.kBrushless
        )
        self.Rollers = rev.SparkMax(
            DriveConstants.Rollers, rev.SparkLowLevel.MotorType.kBrushless
        )
        self.Arm = rev.SparkMax(
            DriveConstants.Arm, rev.SparkLowLevel.MotorType.kBrushless
        )
        self.Index = rev.SparkMax(
            DriveConstants.Index, rev.SparkLowLevel.MotorType.kBrushless
        )

        self.ArmEncoder = self.Arm.getEncoder()
        self.ArmMaxPos =-0.2 # how far up. Add a little so it will hit the frame less.
        self.ArmMinPos =-30  # how far down


    def startArm(self, speed: float):
        position = self.ArmEncoder.getPosition()

        if speed > 0 and position >= self.ArmMaxPos:
            self.Arm.set(0)
        elif speed < 0 and position <= self.ArmMinPos:
            self.Arm.set(0)
        else:
            self.Arm.set(speed)

    def startIntake(self, speed: float):
        self.Rollers.set(speed)

    def stopIntake(self):
        self.Rollers.set(0)

    def stopArm(self):
        self.Arm.set(0)

    def startBed(self,speed):
        self.Bed.set(speed)

    def stopBed(self):
        self.Bed.set(0)
    
    def startIndex(self,speed):
        self.Index.set(speed)
    def stopIndex(self):
        self.Index.set(0)

