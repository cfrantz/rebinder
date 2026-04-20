/**
 * @file math_subset.h
 * A subset of libc math functions and constants.
 */

#ifndef MATH_SUBSET_H_
#define MATH_SUBSET_H_

#define M_PI 3.14159265358979323846
#define M_E  2.71828182845904523536

#define MATH_VERSION 0x01020304

double sin(double x);
double cos(double x);
double tan(double x);
double sqrt(double x);
double pow(double base, double exp);
double atan2(double y, double x);

#endif // MATH_SUBSET_H_
