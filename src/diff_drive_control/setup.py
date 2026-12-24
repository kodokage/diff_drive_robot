from setuptools import find_packages, setup

package_name = 'diff_drive_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='afini',
    maintainer_email='allaputaafini@gmail.com',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        'differential_drive_kinematics = diff_drive_control.differential_drive_kinematics:main',
        'wheel_odometry = diff_drive_control.wheel_odometry:main',
        'rectangle_trajectory = diff_drive_control.rectangle_trajectory:main',
        ],
    },
)
