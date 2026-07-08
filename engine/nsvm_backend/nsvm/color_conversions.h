#ifndef NSVM_COLOR_CONVERSIONS_H_INCLUDED
#define NSVM_COLOR_CONVERSIONS_H_INCLUDED

struct hsv_color {
    NSVM_DOUBLE hue;
    NSVM_DOUBLE saturation;
    NSVM_DOUBLE value;
};

struct rgb_color {
    NSVM_DOUBLE red;
    NSVM_DOUBLE green;
    NSVM_DOUBLE blue;
};

static void hue_to_rgb(double hue, struct rgb_color* output) {
    hue = fmod(hue, 360.0);
    hue = hue >= 0 ? hue : hue + 360.0;
    double hue_divided = hue / 60.0;
    double r = hue_divided - floor(hue_divided);

    if (hue_divided < 1.0) {
        output->red = 1.0;
        output->green = r;
        output->blue = 0.0;
    } else if (hue_divided < 2.0) {
        output->red = 1-r;
        output->green = 1.0;
        output->blue = 0.0;
    } else if (hue_divided < 3.0) {
        output->red = 0.0;
        output->green = 1.0;
        output->blue = r;
    } else if (hue_divided < 4.0) {
        output->red = 0.0;
        output->green = 1-r;
        output->blue = 1.0;
    } else if (hue_divided < 5.0) {
        output->red = r;
        output->green = 0.0;
        output->blue = 1.0;
    } else if (hue_divided < 6.0) {
        output->red = 1.0;
        output->green = 0.0;
        output->blue = 1-r;
    } else { // modulo might not always work perfectly with floats
        output->red = 1.0;
        output->green = r;
        output->blue = 0.0;
    }
}

static double apply_saturation_and_value(double hue_only_intensity, double saturation, double value) {
    return (hue_only_intensity*saturation + (1-saturation))*value;
}

static double rgb_minimum(struct rgb_color* input) {
    return fmin(fmin(input->red, input->green), input->blue);
}

static double rgb_maximum(struct rgb_color* input) {
    return fmax(fmax(input->red, input->green), input->blue);
}

static double rgb_to_value_helper(double minimum, double maximum) {
    double value = maximum;

    if (value <= 0.0) {
        value = minimum;
    }

    return value;
}

static double rgb_to_saturation_helper(double minimum, double maximum, double value) {
    if (isnan(value)) return NAN;
    if (value == 0.0) return 0.0;
    return (maximum - minimum)/fabs(value);
}

static double rgb_to_hue_helper(struct rgb_color* input, double minimum, double maximum, double value, double saturation) {
    if (isnan(saturation)) return NAN;
    if (saturation == 0) return 0.0;

    double red;
    double green;
    double blue;

    if (value > 0.0) {
        red = input->red - minimum;
        green = input->green - minimum;
        blue = input->blue - minimum;
    } else {
        red = - input->red + maximum;
        green = - input->green + maximum;
        blue = - input->blue + maximum;
    }

    double hue = 0.0;

    if (red >= green && red >= blue) {
        hue = (green/red) - (blue/red);
    } else if (green >= red && green >= blue) {
        hue = 2 + (blue/green) - (red/green);
    } else if (blue >= red && blue >= green) {
        hue = 4 + (red/blue) - (green/blue);
    }
    
    hue = fmod(hue*60.0, 360);
    hue = hue < 0.0 ? hue + 360 : hue;
    return hue;
}

#endif //NSVM_COLOR_CONVERSIONS_H_INCLUDED
